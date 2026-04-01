"""
Фоновый сервис импорта резюме с hh.ru через CDP-браузер.

Поток:
  1. ``start_import`` выставляет статус ``running`` и запускает корутину в фоне.
  2. ``_do_import`` подключается к уже запущенному браузеру через CDP,
     навигирует страницу со всеми резюме и последовательно обрабатывает каждое.
  3. ``_process_resume`` скачивает PDF резюме, конвертирует в markdown,
     очищает текст через ``CvCleaner`` и сохраняет в БД.
  4. ``get_status`` возвращает текущее состояние задачи для polling-а со стороны
     фронтенда.
"""

import asyncio
import os
import tempfile
from enum import Enum

import pymupdf4llm
from playwright.async_api import Page, async_playwright

from app.db.session import SessionLocal
from app.models.resume import Resume
from app.services.browser_behavior import behavior
from app.utils.cv_cleaner import CvCleaner
from app.utils.logger import get_logger

logger = get_logger(__name__)

_cleaner = CvCleaner()

_DOWNLOADS_DIR = tempfile.gettempdir()

_CV_HEADER = "h3[data-qa='title']"
_DOWNLOAD_BUTTON = "button[data-qa='resume-download-button']"
_DOWNLOAD_PDF_VARIANT = "span:text('Adobe Reader · pdf')"


class ImportStatus(str, Enum):
    idle = "idle"
    running = "running"
    error = "error"


class _ImportState:
    status: ImportStatus = ImportStatus.idle
    error: str | None = None


_state = _ImportState()


def get_status() -> dict:
    """Возвращает текущий статус и сообщение об ошибке (если есть)."""
    return {"status": _state.status, "error": _state.error}


def start_import(cdp_url: str) -> bool:
    """
    Запускает фоновую задачу импорта.

    Выставляет статус в ``running`` синхронно перед тем как создать задачу,
    чтобы повторный запрос до реального старта задачи тоже получил
    ``already_running``.

    Возвращает ``True``, если задача запущена, ``False`` — если уже работает.
    """
    if _state.status == ImportStatus.running:
        return False

    _state.status = ImportStatus.running
    _state.error = None

    asyncio.create_task(_run_import(cdp_url))

    return True


async def _run_import(cdp_url: str) -> None:
    """
    Обёртка верхнего уровня: перехватывает все необработанные исключения из
    ``_do_import`` и переводит статус в ``error``, чтобы фронтенд мог это
    заметить при следующем polling-е.
    """
    try:
        await _do_import(cdp_url)
        _state.status = ImportStatus.idle
    except Exception as exc:
        logger.exception("Resume import failed")
        _state.error = str(exc)
        _state.status = ImportStatus.error


async def _do_import(cdp_url: str) -> None:
    """
    Основная логика импорта.

    Подключается к браузеру через CDP по адресу ``cdp_url`` (формат
    ``http://localhost:9222``). Использует первый открытый контекст и страницу;
    если их нет — создаёт новые.

    После того как страница со всеми резюме загружена, определяет их количество
    и поочерёдно обрабатывает каждое, возвращаясь назад после каждого.
    Ошибка при обработке одного резюме не прерывает весь цикл.
    """
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(cdp_url)
        context = (
            browser.contexts[0] if browser.contexts else await browser.new_context()
        )

        page = await context.new_page()

        await page.goto("https://hh.ru/applicant/my_resumes")
        await page.wait_for_load_state("domcontentloaded")

        logger.info("Открыта страница со всеми резюме")

        await behavior.simulate_random_mouse_movement(page)

        count = await page.locator(_CV_HEADER).count()

        logger.info(f"Найдено резюме: {count}")

        if count == 0:
            return

        # Прокрутить до последнего заголовка, чтобы убедиться,
        # что все резюме подгружены в DOM.
        await behavior.scroll_to_the_bottom(page, page.locator(_CV_HEADER).last)

        for i in range(count):
            try:
                await _process_resume(page, i)
            except Exception:
                logger.exception(f"Ошибка при обработке резюме #{i}")

            if i < count - 1:
                await page.go_back(wait_until="domcontentloaded")

    logger.info("Импорт резюме завершён")


async def _process_resume(page: Page, index: int) -> None:
    """
    Обрабатывает одно резюме по его индексу в списке на странице.

    Шаги:
    1. Кликает на заголовок резюме.
    2. Извлекает ``resume_id`` из URL страницы.
    3. Открывает дропдаун скачивания и загружает PDF.
    4. Конвертирует PDF в markdown, очищает через ``CvCleaner``.
    5. Сохраняет или обновляет запись в БД.
    """
    header = page.locator(_CV_HEADER).nth(index)
    header_text = (await header.text_content() or "").strip()

    await behavior.simulate_random_mouse_movement(page)

    await behavior.click_on_element(page, header)

    # Прокрутить до кнопки скачивания перед тем как нажать.
    await behavior.click_on_element(page, page.locator(_DOWNLOAD_BUTTON))

    resume_id: str = await page.evaluate("window.location.pathname.split('/').pop()")

    print(f"resume_id: {resume_id}, page.url: {page.url}")

    if not resume_id:
        logger.warning(f"Не удалось получить resume_id для резюме #{index}")
        return

    pdf_path = os.path.join(_DOWNLOADS_DIR, f"pyhh_resume_{resume_id}.pdf")

    async with page.expect_download() as dl_info:
        await behavior.click_on_element(page, page.locator(_DOWNLOAD_PDF_VARIANT))

    download = await dl_info.value

    try:
        await download.save_as(pdf_path)
    except Exception as exc:
        logger.warning(f"save_as failed ({exc}), falling back to direct download")
        response = await page.request.get(download.url)

        with open(pdf_path, "wb") as f:
            f.write(await response.body())

    logger.info(f"Скачано резюме «{header_text}» ({resume_id})")

    try:
        raw_md: str = pymupdf4llm.to_markdown(pdf_path)
        content = _cleaner.clean(raw_md)
    finally:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

    _upsert_resume(resume_id=resume_id, name=header_text or resume_id, content=content)

    logger.info(f"Сохранено резюме «{header_text}» ({resume_id})")


def _upsert_resume(resume_id: str, name: str, content: str) -> None:
    """
    Создаёт новую запись резюме или обновляет существующую.

    При создании выставляет фиксированные значения:
    ``is_imported=True``, ``experience="3-6 лет"``,
    ``work_type=["Удаленно"]``, ``used_in_vacancy_search=True``.

    При обновлении перезаписывает только ``name``, ``content``
    и ``is_imported`` — пользовательские настройки (experience, work_type)
    не трогаются.
    """
    db = SessionLocal()

    try:
        obj = db.query(Resume).filter(Resume.resume_id == resume_id).first()

        if obj is None:
            obj = Resume(
                resume_id=resume_id,
                name=name,
                content=content,
                is_imported=True,
                used_in_vacancy_search=True,
                experience="От 3 до 6 лет",
                work_type=["Удалённо"],
            )

            db.add(obj)
        else:
            obj.name = name
            obj.content = content
            obj.is_imported = True

        db.commit()
    finally:
        db.close()
