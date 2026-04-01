"""Сервис отправки Telegram-уведомлений о найденных вакансиях.

Использует Bot API напрямую через httpx, без тяжёлых Telegram-библиотек.
Формат сообщения: MarkdownV2.
"""

from app.utils.logger import get_logger
from typing import TYPE_CHECKING

import httpx

if TYPE_CHECKING:
    from app.models.settings import Settings
    from app.models.vacancy import Vacancy

logger = get_logger(__name__)

_TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"


def _escape_md(text: str) -> str:
    """
    Экранирует специальные символы для Telegram MarkdownV2.
    Все символы из официального списка должны быть предварены обратным слешем.
    """

    special = r"_*[]()~`>#+-=|{}.!"

    for ch in special:
        text = text.replace(ch, f"\\{ch}")

    return text


def _build_message(vacancy: "Vacancy") -> str:
    """
    Формирует текст Telegram-уведомления с основными данными о вакансии.

    Структура:
      🔍 Название (жирное)
      ⭐ Оценка вакансии
      🎯 Оценка соответствия (если есть)
      📄 Резюме (если найдено)
      base_info
      ✅ Плюсы (quote-блок с нумерацией)
      ❌ Минусы (quote-блок с нумерацией)
      🔑 Ключевые слова для резюме (quote-блок с нумерацией)
      🔗 Ссылка на вакансию
    """

    lines: list[str] = [
        f"🔍 *{_escape_md(vacancy.title)}*",
        f"⭐ Оценка вакансии: *{int(vacancy.score or 0)}/100*",
    ]

    if vacancy.correlation_score is not None:
        lines.append(f"🎯 Оценка соответствия: *{int(vacancy.correlation_score)}%*")

    if vacancy.related_resume_obj:
        lines.append(f"📄 Резюме: _{_escape_md(vacancy.related_resume_obj.name)}_")

    if vacancy.base_info:
        lines.append("")
        lines.append(f"> {_escape_md(vacancy.base_info).replace('\n', '\n> ')}")

    if vacancy.pros:
        lines.append("")
        lines.append("✅ *Плюсы:*")
        lines.extend(f">{i + 1}\\. {_escape_md(p)}" for i, p in enumerate(vacancy.pros))

    if vacancy.cons:
        lines.append("")
        lines.append("❌ *Минусы:*")
        lines.extend(f">{i + 1}\\. {_escape_md(c)}" for i, c in enumerate(vacancy.cons))

    if vacancy.keywords_to_add:
        lines.append("")
        lines.append("🔑 *Добавить в резюме:*")
        lines.extend(f">{i + 1}\\. {_escape_md(k)}" for i, k in enumerate(vacancy.keywords_to_add))

    # Экранируем точку в URL — она тоже специальный символ в MarkdownV2.
    lines.append("")
    lines.append(f"🔗 https://hh\\.ru/vacancy/{_escape_md(vacancy.vacancy_id)}")

    return "\n".join(lines)


async def send_vacancy_notification(settings: "Settings", vacancy: "Vacancy") -> bool:
    """
    Отправляет уведомление о вакансии в Telegram-чат.

    Возвращает ``True`` при успехе.
    Возвращает ``False`` если Telegram не настроен или произошла ошибка —
    в этом случае pipeline всё равно считается завершённым.
    """

    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        logger.warning("Telegram не настроен (bot_token или chat_id пусты) — пропускаем уведомление")
        return False

    text = _build_message(vacancy)
    url = _TELEGRAM_API.format(token=settings.telegram_bot_token)

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(
                url,
                json={
                    "chat_id": settings.telegram_chat_id,
                    "text": text,
                    "parse_mode": "MarkdownV2",
                    "disable_web_page_preview": False,
                },
            )

            response.raise_for_status()

            logger.info(f"Уведомление о вакансии '{vacancy.title}' отправлено в Telegram")

            return True

        except httpx.HTTPStatusError as exc:
            logger.error(
                f"Telegram API вернул ошибку {exc.response.status_code}: {exc.response.text}"
            )
        except Exception as exc:
            logger.error(f"Не удалось отправить уведомление в Telegram: {exc}")

    return False
