"""Браузерная автоматизация поиска вакансий на hh.ru.

Подключается к уже запущенному браузеру через CDP, обходит страницы
результатов поиска и сохраняет найденные вакансии в БД.
После коммита SQLAlchemy-хук автоматически запускает pipeline.
"""

from app.utils.logger import get_logger
import re
from dataclasses import dataclass

from playwright.async_api import Page, async_playwright

from app.db.session import SessionLocal
from app.models.resume import Resume
from app.models.vacancy import Vacancy, VacancyStatus
from app.services import settings_service
from app.services.browser_behavior import behavior
from .url import build_search_url

logger = get_logger(__name__)

# ── CSS-локаторы элементов на страницах hh.ru ─────────────────────────────────

# Ссылка на вакансию в списке результатов поиска.
_VACANCY_LINK_LOCATOR = "div[data-qa=vacancy-serp__vacancy] a[data-qa=serp-item__title]"

# Блок с мета-информацией (компания, зарплата, формат работы).
# Выбирает родительский контейнер, содержащий .vacancy-title.
_VACANCY_INFO_LOCATOR = ":has(> .vacancy-title)"

# Основной текст описания вакансии.
_VACANCY_TEXT_LOCATOR = "div[data-qa=vacancy-description]"


@dataclass
class _VacancyData:
    """Данные вакансии, собранные со страницы hh.ru."""

    vacancy_id: str
    title: str
    base_info: str
    content: str


# ── Точка входа ───────────────────────────────────────────────────────────────


async def _do_search() -> None:
    """
    Основная логика поиска вакансий.

    Для каждого импортированного резюме с ``used_in_vacancy_search=True``
    строит URL поиска на hh.ru, обходит страницу результатов и сохраняет
    найденные новые вакансии в БД.

    Требует запущенного браузера, к которому можно подключиться по CDP.
    """

    db = SessionLocal()

    try:
        settings = settings_service.get_or_create(db)
        cdp_url = settings.cdp_url

        resumes = (
            db.query(Resume)
            .filter(Resume.is_imported == True, Resume.used_in_vacancy_search == True)  # noqa: E712
            .all()
        )
    finally:
        db.close()

    if not resumes:
        logger.info("Нет импортированных резюме для поиска вакансий")
        return

    logger.info(f"Запускаем поиск для {len(resumes)} резюме")

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(cdp_url)

        context = (
            browser.contexts[0] if browser.contexts else await browser.new_context()
        )

        page = await context.new_page()

        # Набор vacancy_id, найденных в текущей сессии.
        # Дедупликация: одна вакансия может появиться в нескольких поисках.
        seen_ids: set[str] = set()

        for resume in resumes:
            search_url = build_search_url(resume)

            logger.info(f"Открываем страницу поиска для резюме '{resume.name}'")

            try:
                await page.goto(search_url)
                await page.wait_for_load_state("domcontentloaded")

                await behavior.simulate_random_mouse_movement(page)

                await _collect_and_save(page, resume, seen_ids)

            except Exception:
                logger.exception(f"Ошибка при поиске для резюме '{resume.name}'")

        await page.close()

    logger.info("Поиск вакансий завершён")


# ── Сбор вакансий со страницы поиска ─────────────────────────────────────────


def _extract_vacancy_id(href: str) -> str | None:
    """Извлекает числовой ID вакансии из URL вида /vacancy/12345678."""

    match = re.search(r"/vacancy/(\d+)", href)

    return match.group(1) if match else None


async def _collect_and_save(
    page: Page,
    resume: Resume,
    seen_ids: set[str],
) -> None:
    """
    Обходит страницу поиска и сохраняет все новые вакансии в БД.

    Для каждой вакансии:
    1. Прокручиваем список до ссылки на вакансию.
    2. Проверяем, что она ещё не в БД и не в текущей сессии.
    3. Открываем страницу вакансии в новой вкладке, читаем текст.
    4. Сохраняем в БД со статусом ``new`` — хук автоматически запустит pipeline.
    """

    vacancy_index = 0

    while True:
        vacancy_link = await behavior.scroll_until_found(
            page, _VACANCY_LINK_LOCATOR, vacancy_index
        )

        if vacancy_link is None:
            logger.info(f"Список вакансий завершился (резюме '{resume.name}')")
            break

        href = await vacancy_link.get_attribute("href")
        title = (await vacancy_link.inner_text()).strip()

        if not href:
            logger.warning(f"У вакансии '{title}' нет href, пропускаем")
            vacancy_index += 1
            continue

        vacancy_id = _extract_vacancy_id(href)

        if not vacancy_id:
            logger.warning(f"Не удалось извлечь vacancy_id из '{href}', пропускаем")
            vacancy_index += 1
            continue

        # Дедупликация внутри текущей сессии поиска.
        if vacancy_id in seen_ids:
            logger.debug(
                f"Вакансия {vacancy_id} уже обработана в этой сессии, пропускаем"
            )
            vacancy_index += 1
            continue

        # Проверяем наличие в БД.
        if _vacancy_exists_in_db(vacancy_id):
            logger.debug(f"Вакансия {vacancy_id} уже в БД, пропускаем")
            vacancy_index += 1
            continue

        logger.info(f"Открываем вакансию: '{title}' (id={vacancy_id})")

        # Скроллим к ссылке и кликаем — вакансия откроется в новой вкладке.
        await vacancy_link.scroll_into_view_if_needed()

        async with page.context.expect_page() as new_page_info:
            await behavior.click_on_element(page, vacancy_link)

        vacancy_page = await new_page_info.value

        await vacancy_page.wait_for_load_state("domcontentloaded")
        await behavior.simulate_random_mouse_movement(vacancy_page)

        # Краткая информация: компания, зарплата, формат работы.
        try:
            base_info = await vacancy_page.locator(_VACANCY_INFO_LOCATOR).inner_text(
                timeout=5000
            )
            base_info = base_info.strip()
        except Exception:
            logger.warning(f"Не удалось извлечь base_info для вакансии {vacancy_id}")
            base_info = ""

        # Основной текст описания.
        vacancy_text_el = vacancy_page.locator(_VACANCY_TEXT_LOCATOR)

        try:
            vacancy_text = await vacancy_text_el.inner_text(timeout=5000)
        except Exception:
            logger.warning(f"Не удалось извлечь текст вакансии {vacancy_id}")
            vacancy_text = ""

        # Имитируем чтение: прокручиваем до конца описания.
        try:
            await vacancy_text_el.evaluate(
                "el => el.scrollIntoView({ behavior: 'smooth', block: 'end' })"
            )
        except Exception:
            logger.debug(f"Не удалось прокрутить страницу вакансии {vacancy_id}")

        await behavior.random_wait(vacancy_page)
        await vacancy_page.close()

        full_content = f"{title}\n\n{base_info}\n\n{vacancy_text}".strip()

        data = _VacancyData(
            vacancy_id=vacancy_id,
            title=title,
            base_info=base_info,
            content=full_content,
        )

        # Сохраняем — after_commit хук запустит pipeline.
        _save_vacancy(data)

        seen_ids.add(vacancy_id)

        logger.info(f"Вакансия '{title}' (id={vacancy_id}) сохранена в БД")

        # Пауза между вакансиями.
        await behavior.random_wait(page)

        vacancy_index += 1


# ── Работа с БД ───────────────────────────────────────────────────────────────


def _vacancy_exists_in_db(vacancy_id: str) -> bool:
    """Проверяет наличие вакансии в БД по её hh.ru ID."""

    db = SessionLocal()

    try:
        return (
            db.query(Vacancy).filter(Vacancy.vacancy_id == vacancy_id).first()
            is not None
        )
    finally:
        db.close()


def _save_vacancy(data: _VacancyData) -> None:
    """
    Создаёт новую запись вакансии в БД со статусом ``new``.

    После коммита SQLAlchemy-хук запускает ``run_pipeline`` для этой вакансии.
    """

    db = SessionLocal()

    try:
        obj = Vacancy(
            vacancy_id=data.vacancy_id,
            title=data.title,
            base_info=data.base_info,
            content=data.content,
            status=VacancyStatus.new,
        )

        db.add(obj)
        db.commit()

    finally:
        db.close()
