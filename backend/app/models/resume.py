from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, utcnow

if TYPE_CHECKING:
    from app.models.vacancy import Vacancy


class Resume(Base):
    """Резюме пользователя.

    Может быть создано вручную или импортировано с hh.ru.
    Настройки поиска (опыт, формат работы) хранятся прямо в этой таблице,
    а не в отдельной — чтобы не усложнять запросы лишним JOIN-ом.
    """

    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Публичный идентификатор, используемый в API (UUID).
    # Внутренний числовой id не раскрывается наружу.
    resume_id: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    # Произвольное название резюме, заданное пользователем.
    name: Mapped[str] = mapped_column(String, nullable=False)

    # Полный текст резюме (markdown / plain text).
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # True, если резюме было получено с hh.ru через автоимпорт.
    is_imported: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Если True — резюме участвует в автоматическом поиске вакансий.
    used_in_vacancy_search: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # ── ResumeSettings (встроено в таблицу) ──────────────────────────────────

    # Желаемый уровень опыта, например "1–3 года" или "Нет опыта".
    experience: Mapped[str] = mapped_column(String, nullable=False, default="")

    # Желаемые форматы занятости.
    # Возможные значения: "Удалённо", "В офисе", "Гибрид", "Частичная занятость".
    work_type: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    # ── Служебные поля ────────────────────────────────────────────────────────

    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[str] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Вакансии, привязанные к этому резюме.
    vacancies: Mapped[list[Vacancy]] = relationship("Vacancy", back_populates="related_resume_obj")
