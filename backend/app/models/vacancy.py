from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, utcnow

if TYPE_CHECKING:
    from app.models.resume import Resume


class Vacancy(Base):
    """Вакансия, найденная на hh.ru или добавленная вручную.

    После LLM-оценки заполняются поля score, pros, cons, keywords_to_add
    и experience_examples_to_add. До оценки они равны NULL.
    """

    __tablename__ = "vacancies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Публичный идентификатор вакансии в API.
    # При синхронизации с hh.ru сюда записывается hh-шный id вакансии,
    # при ручном создании — генерируется UUID.
    vacancy_id: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    # Название должности из объявления.
    title: Mapped[str] = mapped_column(String, nullable=False)

    # Итоговая оценка соответствия вакансии профилю (0–10), проставляется LLM.
    score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Краткая сводка: компания, город, зарплата и т.п. (plain text / markdown).
    base_info: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # Полный текст объявления.
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # True, если пользователь уже получил Telegram-уведомление об этой вакансии.
    has_notified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # ── Связь с резюме ────────────────────────────────────────────────────────

    # FK на resumes.id — резюме, под которое искалась вакансия.
    related_resume_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("resumes.id"), nullable=True
    )
    related_resume_obj: Mapped[Resume | None] = relationship("Resume", back_populates="vacancies")

    # ── Результаты LLM-анализа ────────────────────────────────────────────────

    # Количество ключевых слов из резюме, найденных в тексте вакансии.
    matched_phrases_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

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
