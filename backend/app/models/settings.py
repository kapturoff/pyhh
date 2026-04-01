from sqlalchemy import DateTime, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utcnow


class Settings(Base):
    """Глобальные настройки приложения.

    В таблице всегда ровно одна строка (id = 1).
    При первом обращении запись создаётся автоматически с дефолтными значениями.
    """

    __tablename__ = "settings"

    # Фиксированный первичный ключ — таблица хранит единственную конфигурацию.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)

    # ── Браузер (CDP) ─────────────────────────────────────────────────────────

    # URL для подключения через Chrome DevTools Protocol.
    # Запустить Chrome: --remote-debugging-port=9222
    cdp_url: Mapped[str] = mapped_column(String, nullable=False, default="http://localhost:9222")

    # ── Telegram ──────────────────────────────────────────────────────────────

    # Токен бота, полученный от @BotFather.
    telegram_bot_token: Mapped[str] = mapped_column(String, nullable=False, default="")

    # ID чата, в который бот отправляет уведомления о новых вакансиях.
    telegram_chat_id: Mapped[str] = mapped_column(String, nullable=False, default="")

    # ── Поиск вакансий (hh.ru) ────────────────────────────────────────────────

    # Интервал между автоматическими проверками новых вакансий (в минутах).
    # 0 — автопоиск отключён.
    hh_frequency: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Минимальная общая оценка вакансии (0–100), при которой запускается
    # детальный анализ (quick_match + detailed_match + Telegram-уведомление).
    # Вакансии ниже порога переводятся сразу в notified без уведомления.
    hh_min_score: Mapped[int] = mapped_column(Integer, nullable=False, default=50)

    # ── Ollama (LLM-оценка вакансий) ─────────────────────────────────────────

    # Адрес сервера Ollama.
    ollama_host: Mapped[str] = mapped_column(String, nullable=False, default="https://ollama.com")

    # API-ключ для доступа к Ollama Cloud (Bearer-токен).
    # Пустая строка означает, что авторизация не используется (локальный сервер).
    ollama_api_key: Mapped[str] = mapped_column(String, nullable=False, default="")

    # Название модели, загруженной на Ollama-сервере, например "llama3.2".
    ollama_model: Mapped[str] = mapped_column(String, nullable=False, default="minimax-m2.7:cloud")

    # Дополнительный текст, добавляемый к промпту при оценке вакансии.
    llm_instructions: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # Технологии пользователя с оценкой интереса (0–10).
    # Формат: [{"name": "Python", "score": 8}, {"name": "PHP", "score": 1}, ...]
    technologies: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    # ── Служебные поля ────────────────────────────────────────────────────────

    updated_at: Mapped[str] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
