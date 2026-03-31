"""Управление состоянием фонового поиска вакансий."""

from enum import Enum


class SearchStatus(str, Enum):
    idle = "idle"
    running = "running"
    error = "error"


class _SearchState:
    status: SearchStatus = SearchStatus.idle
    error: str | None = None


# Глобальный синглтон состояния — один на весь процесс.
_state = _SearchState()


def get_status() -> dict:
    """Возвращает текущий статус поиска и сообщение об ошибке (если есть)."""

    return {"status": _state.status, "error": _state.error}
