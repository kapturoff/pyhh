"""
Планировщик автоматического поиска вакансий.

Просыпается раз в минуту и сверяется с настройкой ``hh_frequency`` из БД.
Если с последнего запуска прошло >= frequency минут — запускает новый поиск
(при условии что поиск сейчас не выполняется).

Минимальный интервал: 1 минута (значения < 1 отключают поиск).
"""

import asyncio
from app.utils.logger import get_logger
from datetime import datetime, timezone

from app.db.session import SessionLocal
from app.services import hh_search_service, settings_service

logger = get_logger(__name__)

# Периодичность самой петли планировщика в секундах.
# Не стоит делать меньше 60 — частота поиска не может быть ниже 1 минуты.
_LOOP_INTERVAL_S = 60

_last_run: datetime | None = None
_task: asyncio.Task | None = None


async def _scheduler_loop() -> None:
    """
    Фоновая петля: просыпается каждые ``_LOOP_INTERVAL_S`` секунд
    и вызывает ``_tick``.
    """

    while True:
        await asyncio.sleep(_LOOP_INTERVAL_S)

        try:
            await _tick()
        except Exception:
            logger.exception("Необработанная ошибка в цикле планировщика")


async def _tick() -> None:
    """
    Один шаг планировщика: читает ``hh_frequency`` из БД
    и решает, нужно ли запускать поиск прямо сейчас.
    """

    global _last_run

    db = SessionLocal()

    try:
        settings = settings_service.get_or_create(db)
        frequency = settings.hh_frequency
    finally:
        db.close()

    # frequency == 0 (или отрицательное) — поиск отключён.
    if frequency < 1:
        return

    now = datetime.now(timezone.utc)

    if _last_run is not None:
        elapsed_minutes = (now - _last_run).total_seconds() / 60

        if elapsed_minutes < frequency:
            return

    started = hh_search_service.start_search()

    if started:
        _last_run = now
        logger.info(f"Планировщик запустил поиск вакансий (интервал: {frequency} мин)")
    else:
        logger.debug("Поиск уже выполняется — пропускаем запуск")


def start_scheduler() -> None:
    """
    Запускает фоновую задачу планировщика.
    Вызывается один раз при старте приложения из lifespan.
    """

    global _task

    _task = asyncio.create_task(_scheduler_loop())

    logger.info("Планировщик поиска вакансий запущен")


async def stop_scheduler() -> None:
    """Останавливает планировщик при завершении работы приложения."""

    global _task

    if _task is not None:
        _task.cancel()

        try:
            await _task
        except asyncio.CancelledError:
            pass

        _task = None

        logger.info("Планировщик поиска вакансий остановлен")
