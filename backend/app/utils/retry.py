"""Вспомогательная утилита для повторных попыток асинхронного вызова.

Используется для нестабильных внешних вызовов: Ollama, Telegram API и т.д.
"""

import asyncio
import logging
from collections.abc import Awaitable, Callable
from typing import TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")

DEFAULT_ATTEMPTS = 3
DEFAULT_DELAY_S = 2.0
DEFAULT_BACKOFF = 2.0


async def retry(
    fn: Callable[[], Awaitable[T]],
    attempts: int = DEFAULT_ATTEMPTS,
    delay: float = DEFAULT_DELAY_S,
    backoff: float = DEFAULT_BACKOFF,
    label: str = "",
) -> T:
    """
    Повторяет асинхронный вызов ``fn`` при возникновении исключения.

    - attempts  — максимальное число попыток
    - delay     — начальная пауза между попытками (секунды)
    - backoff   — множитель увеличения паузы после каждой неудачи
    - label     — человекочитаемое название вызова для логов

    Пример:
        result = await retry(lambda: client.chat(...), label="score_vacancy")
    """

    last_error: Exception

    for attempt in range(1, attempts + 1):
        try:
            return await fn()
        except Exception as e:
            last_error = e

            if attempt == attempts:
                break

            wait = delay * (backoff ** (attempt - 1))
            name = f'"{label}" ' if label else ""

            logger.warning(
                f"Попытка {attempt}/{attempts} {name}завершилась ошибкой: {e}. "
                f"Повтор через {wait:.1f}с."
            )

            await asyncio.sleep(wait)

    logger.error(f"Все {attempts} попытки {f'для \"{label}\" ' if label else ''}исчерпаны.")

    raise last_error
