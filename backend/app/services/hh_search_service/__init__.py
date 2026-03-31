"""Сервис поиска вакансий на hh.ru.

Публичный API:
  - ``start_search()``             — запустить поиск немедленно
  - ``get_status()``               — текущий статус фонового поиска
  - ``run_pipeline(vacancy_id)``   — запустить/возобновить pipeline вакансии
  - ``recover_stuck_pipelines()``  — восстановить незавершённые pipeline

Импорт пакета автоматически регистрирует SQLAlchemy-хуки (через ``hooks``),
которые запускают pipeline для ЛЮБОЙ новой вакансии, независимо от того,
каким способом она была создана.
"""

import asyncio

from app.utils.logger import get_logger

# Импорт hooks регистрирует SQLAlchemy-события at import time.
from . import hooks as _hooks  # noqa: F401
from .pipeline import recover_stuck_pipelines, run_pipeline
from .state import SearchStatus, _state, get_status

logger = get_logger(__name__)

__all__ = [
    "start_search",
    "get_status",
    "run_pipeline",
    "recover_stuck_pipelines",
]


def start_search() -> bool:
    """
    Запускает фоновую задачу поиска вакансий.

    Возвращает ``True`` если задача запущена, ``False`` если поиск уже идёт.
    Статус выставляется в ``running`` синхронно, чтобы повторный вызов
    до реального старта тоже получил ``False``.
    """

    if _state.status == SearchStatus.running:
        return False

    _state.status = SearchStatus.running
    _state.error = None

    asyncio.create_task(_run_search())

    return True


async def _run_search() -> None:
    """
    Обёртка запуска поиска: перехватывает необработанные исключения и
    переводит статус в ``error`` для отображения на фронтенде.
    """

    # Ленивый импорт browser._do_search разрывает потенциальные
    # циклические зависимости при инициализации пакета.
    from .browser import _do_search

    try:
        await _do_search()
        _state.status = SearchStatus.idle

    except Exception as exc:
        logger.exception("Поиск вакансий завершился с ошибкой")
        _state.error = str(exc)
        _state.status = SearchStatus.error
