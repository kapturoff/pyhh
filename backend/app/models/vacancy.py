from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, utcnow

if TYPE_CHECKING:
    from app.models.resume import Resume


class VacancyStatus(str, Enum):
    """Стадии pipeline обработки вакансии.

    Переходы:
      new → scored → matched → detailed → notified
    При сбое pipeline статус остаётся на последнем успешно завершённом шаге,
    и recovery-механизм продолжает с него.
    """

    # Только что найдена: title + content сохранены, оценки ещё нет.
    new = "new"

    # Ollama выставила общую оценку (score), резюме ещё не подобрано.
    scored = "scored"

    # Лучшее резюме найдено и прикреплено (related_resume_id заполнен).
    matched = "matched"

    # Детальный анализ завершён (pros, cons, keywords_to_add и пр. заполнены).
    detailed = "detailed"

    # Telegram-уведомление отправлено; pipeline завершён.
    notified = "notified"


class Vacancy(Base):
    """Вакансия, найденная на hh.ru или добавленная вручную.

    Pipeline обработки:
      1. new      — вакансия найдена и сохранена
      2. scored   — Ollama оценила вакансию по общим критериям
      3. matched  — выбрано наиболее подходящее резюме
      4. detailed — Ollama провела детальный анализ пары резюме–вакансия
      5. notified — Telegram-уведомление отправлено
    """

    __tablename__ = "vacancies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Публичный идентификатор вакансии в API.
    # При синхронизации с hh.ru сюда записывается hh-шный id вакансии,
    # при ручном создании — генерируется UUID.
    vacancy_id: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    # Название должности из объявления.
    title: Mapped[str] = mapped_column(String, nullable=False)

    # Текущий статус pipeline обработки.
    status: Mapped[str] = mapped_column(String, nullable=False, default=VacancyStatus.new)

    # Итоговая оценка вакансии (0–100), проставляется Ollama на шаге scored.
    score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Оценка соответствия резюме вакансии (0–100), из DetailedMatch.score на шаге detailed.
    correlation_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Краткая сводка: компания, город, зарплата и т.п. (plain text / markdown).
    base_info: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # Полный текст объявления.
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # True, если пользователь уже получил Telegram-уведомление об этой вакансии.
    has_notified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # True, если вакансия архивирована (скрыта из основной выдачи).
    is_archived: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0"
    )

    # ── Связь с резюме ────────────────────────────────────────────────────────

    # FK на resumes.id — наиболее подходящее резюме, подобранное на шаге matched.
    related_resume_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("resumes.id"), nullable=True
    )
    related_resume_obj: Mapped[Resume | None] = relationship("Resume", back_populates="vacancies")

    # ── Результаты LLM-анализа ────────────────────────────────────────────────

    # Количество ключевых слов из вакансии, найденных в резюме (точное совпадение).
    matched_phrases_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Количество требований вакансии, которых нет в резюме.
    unmatched_phrases_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Ключевые слова, которых нет в резюме, но требует вакансия.
    # Пример: ["Kafka", "gRPC"]
    keywords_to_add: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # Примеры опыта, которые стоит добавить в резюме для этой вакансии.
    experience_examples_to_add: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # Плюсы вакансии с точки зрения LLM.
    pros: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # Минусы вакансии с точки зрения LLM.
    cons: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # ── Служебные поля ────────────────────────────────────────────────────────

    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[str] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
