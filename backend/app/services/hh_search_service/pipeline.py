"""Pipeline обработки вакансий.

Принцип работы с БД: сессия открывается только на время SQL-операций
и закрывается ДО любого ``await``-вызова внешнего API (Ollama, Telegram).
Это исключает удержание соединений в ожидании долгих async-операций и
предотвращает исчерпание пула даже при многих параллельных задачах.

Каждый шаг атомарно обновляет ``status`` вакансии в БД.
При сбое статус остаётся на предыдущем шаге, recovery продолжит с него.
"""

import asyncio
from app.utils.logger import get_logger

from app.db.session import SessionLocal
from app.models.resume import Resume
from app.models.vacancy import Vacancy, VacancyStatus
from app.services import settings_service
from app.services.ollama_service import OllamaService
from app.services.telegram_service import send_vacancy_notification

logger = get_logger(__name__)


# ── Публичный API ──────────────────────────────────────────────────────────────


async def run_pipeline(vacancy_id: int) -> None:
    """
    Запускает или возобновляет pipeline обработки вакансии с текущего шага.

    Читает ``status`` из БД и последовательно выполняет только незавершённые
    шаги. При сбое на любом шаге исключение логируется, статус не изменяется,
    следующий recovery продолжит с того же места.
    """

    try:
        # Читаем начальный статус и настройки — коротко, закрываем сразу.
        db = SessionLocal()
        try:
            vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()

            if not vacancy:
                logger.warning(f"run_pipeline: вакансия id={vacancy_id} не найдена в БД")
                return

            settings_obj = settings_service.get_or_create(db)
            ollama = OllamaService(settings_obj)
            min_score = settings_obj.hh_min_score
            status = vacancy.status
            title = vacancy.title
        finally:
            db.close()

        logger.debug(f"Pipeline '{title}' (id={vacancy_id}): статус={status}")

        # Шаг 2: общая оценка вакансии (без резюме).
        if status == VacancyStatus.new:
            status = await _step_score(vacancy_id, ollama)

        # После оценки проверяем порог: вакансии ниже min_score
        # завершаем сразу без детального анализа и уведомления.
        if status == VacancyStatus.scored:
            db = SessionLocal()
            try:
                v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
                score = (v.score or 0) if v else 0
            finally:
                db.close()

            if score < min_score:
                logger.info(
                    f"[pipeline] '{title}' — оценка {score:.0f} ниже порога {min_score}, "
                    f"пропускаем детальный анализ и уведомление"
                )
                _db_skip_to_notified(vacancy_id)
                return

        # Шаг 3: подбор наиболее подходящего резюме через quick_match.
        if status == VacancyStatus.scored:
            status = await _step_match_resume(vacancy_id, ollama)

        # Шаг 4: детальный анализ пары резюме–вакансия.
        if status == VacancyStatus.matched:
            status = await _step_detailed(vacancy_id, ollama)

        # Шаг 5: Telegram-уведомление.
        if status == VacancyStatus.detailed:
            await _step_notify(vacancy_id, settings_obj)

    except Exception:
        logger.exception(f"Критическая ошибка в pipeline вакансии id={vacancy_id}")


async def recover_stuck_pipelines() -> None:
    """
    При старте приложения находит все вакансии с незавершённым pipeline
    (статус не ``notified``) и планирует их обработку.

    Позволяет возобновить прерванные задачи после перезапуска сервера.
    """

    db = SessionLocal()

    try:
        stuck = (
            db.query(Vacancy)
            .filter(Vacancy.status != VacancyStatus.notified)
            .all()
        )

        if not stuck:
            return

        logger.info(f"Recovery: {len(stuck)} незавершённых вакансий, запускаем pipeline")

        for v in stuck:
            asyncio.create_task(run_pipeline(v.id))

    finally:
        db.close()


# ── Шаги pipeline ─────────────────────────────────────────────────────────────
#
# Каждый шаг следует паттерну:
#   1. Короткая сессия → читаем нужные данные → закрываем сессию.
#   2. Async-вызов внешнего API (Ollama / Telegram) — без открытой сессии.
#   3. Короткая сессия → записываем результат, обновляем status → закрываем.


async def _step_score(vacancy_id: int, ollama: OllamaService) -> str:
    """
    Шаг 2: Ollama оценивает вакансию по общим критериям.
    Возвращает новый статус ``scored``.
    """

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        content = v.content
        title = v.title
    finally:
        db.close()

    logger.info(f"[score] '{title}' — запрашиваем оценку у Ollama")

    result = await ollama.score_vacancy(content)

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        v.score = float(result.score)
        v.status = VacancyStatus.scored
        db.commit()
    finally:
        db.close()

    logger.info(f"[score] '{title}' — оценка {result.score}/100 (reasoning: {result.reasoning[:80]}...)")

    return VacancyStatus.scored


async def _step_match_resume(vacancy_id: int, ollama: OllamaService) -> str:
    """
    Шаг 3: подбираем наиболее подходящее резюме через quick_match.

    Запускает ``quick_match`` для всех активных резюме последовательно
    (ограничен общим семафором Ollama) и прикрепляет лучшее к вакансии.
    """

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        vacancy_content = v.content
        title = v.title

        resumes_raw = (
            db.query(Resume)
            .filter(Resume.used_in_vacancy_search == True, Resume.content != "")  # noqa: E712
            .all()
        )
        # Снимаем данные с ORM-объектов до закрытия сессии.
        resume_data = [(r.id, r.name, r.content) for r in resumes_raw]
    finally:
        db.close()

    if not resume_data:
        logger.info(f"[match] '{title}' — активных резюме нет, пропускаем подбор")
        _db_set_status(vacancy_id, VacancyStatus.matched)
        return VacancyStatus.matched

    logger.info(f"[match] '{title}' — сравниваем с {len(resume_data)} резюме")

    async def _match_one(resume_id: int, resume_name: str, resume_content: str) -> tuple[int, str, int]:
        result = await ollama.quick_match(resume_content, vacancy_content)
        return resume_id, resume_name, result.match_percentage

    results = await asyncio.gather(
        *[_match_one(rid, rname, rcontent) for rid, rname, rcontent in resume_data],
        return_exceptions=True,
    )

    best_resume_id: int | None = None
    best_resume_name = ""
    best_score = -1

    for item in results:
        if isinstance(item, Exception):
            logger.warning(f"[match] Ошибка quick_match для одного из резюме: {item}")
            continue

        resume_id, resume_name, pct = item

        logger.debug(f"[match] '{resume_name}' → {pct}%")

        if pct > best_score:
            best_score = pct
            best_resume_id = resume_id
            best_resume_name = resume_name

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        v.related_resume_id = best_resume_id
        v.status = VacancyStatus.matched
        db.commit()
    finally:
        db.close()

    if best_resume_id is not None:
        logger.info(f"[match] '{title}' — лучшее резюме: '{best_resume_name}' ({best_score}%)")
    else:
        logger.warning(f"[match] '{title}' — не удалось подобрать резюме")

    return VacancyStatus.matched


async def _step_detailed(vacancy_id: int, ollama: OllamaService) -> str:
    """
    Шаг 4: детальный анализ пары резюме–вакансия.

    Если резюме не было найдено на шаге matched — сразу переходит к ``detailed``
    с пустыми полями анализа, pipeline не прерывается.
    """

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        title = v.title
        vacancy_content = v.content
        resume_id = v.related_resume_id

        if resume_id is None:
            logger.info(f"[detailed] '{title}' — нет резюме, пропускаем детальный анализ")
            v.status = VacancyStatus.detailed
            db.commit()
            return VacancyStatus.detailed

        resume = db.query(Resume).filter(Resume.id == resume_id).first()

        if resume is None or not resume.content:
            logger.warning(f"[detailed] '{title}' — резюме id={resume_id} не найдено/пустое")
            v.status = VacancyStatus.detailed
            db.commit()
            return VacancyStatus.detailed

        resume_content = resume.content
        resume_name = resume.name
    finally:
        db.close()

    logger.info(f"[detailed] '{title}' — детальный анализ с резюме '{resume_name}'")

    result = await ollama.detailed_match(resume_content, vacancy_content)

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        v.matched_phrases_count = result.matched_phrases_count
        v.unmatched_phrases_count = result.unmatched_phrases_count
        v.keywords_to_add = result.keywords_to_add
        v.experience_examples_to_add = result.experience_examples_to_add
        v.pros = result.pros
        v.cons = result.cons
        v.correlation_score = result.score
        v.status = VacancyStatus.detailed
        db.commit()
    finally:
        db.close()

    logger.info(
        f"[detailed] '{title}' — совпало {result.matched_phrases_count} фраз, "
        f"не совпало {result.unmatched_phrases_count}, итог {result.score}/100"
    )

    return VacancyStatus.detailed


async def _step_notify(vacancy_id: int, settings_obj) -> None:
    """
    Шаг 5: Telegram-уведомление.

    Загружает вакансию и связанное резюме, отсоединяет их от сессии
    (expunge) и только потом вызывает async Telegram API.
    Если Telegram не настроен или отправка не удалась — pipeline всё равно
    завершается (статус ``notified``), чтобы не зациклиться.
    """

    # Загружаем вакансию и резюме, expunge — и закрываем сессию.
    # После expunge атрибуты объектов остаются доступными для чтения,
    # но lazy-load уже не работает (нам это и не нужно).
    db = SessionLocal()
    try:
        vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()

        if vacancy.related_resume_id is not None:
            resume = db.query(Resume).filter(Resume.id == vacancy.related_resume_id).first()
            vacancy.related_resume_obj = resume

            if resume is not None:
                db.expunge(resume)

        db.expunge(vacancy)
    finally:
        db.close()

    logger.info(f"[notify] '{vacancy.title}' — отправляем Telegram-уведомление")

    sent = await send_vacancy_notification(settings_obj, vacancy)

    db = SessionLocal()
    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
        v.has_notified = sent
        v.status = VacancyStatus.notified
        db.commit()
    finally:
        db.close()

    logger.info(f"[notify] '{vacancy.title}' — pipeline завершён (уведомление отправлено: {sent})")


# ── Вспомогательные DB-операции ───────────────────────────────────────────────


def _db_set_status(vacancy_id: int, status: VacancyStatus) -> None:
    """Обновляет только поле ``status`` вакансии."""

    db = SessionLocal()

    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()

        if v:
            v.status = status
            db.commit()
    finally:
        db.close()


def _db_skip_to_notified(vacancy_id: int) -> None:
    """
    Быстрое завершение pipeline для вакансий ниже порога min_score.

    Переводит вакансию сразу в ``notified`` без детального анализа
    и без отправки Telegram-уведомления (has_notified остаётся False).
    """

    db = SessionLocal()

    try:
        v = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()

        if v:
            v.status = VacancyStatus.notified
            v.has_notified = False
            db.commit()
    finally:
        db.close()
