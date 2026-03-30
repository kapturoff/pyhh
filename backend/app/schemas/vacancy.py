from datetime import datetime

from pydantic import BaseModel


class VacancyCreate(BaseModel):
    title: str
    base_info: str = ""
    content: str = ""
    has_notified: bool = False
    related_resume: str | None = None
    score: float | None = None
    matched_phrases_count: int | None = None
    keywords_to_add: list[str] | None = None
    experience_examples_to_add: list[str] | None = None
    pros: list[str] | None = None
    cons: list[str] | None = None


class VacancyUpdate(BaseModel):
    title: str | None = None
    base_info: str | None = None
    content: str | None = None
    has_notified: bool | None = None
    related_resume: str | None = None
    score: float | None = None
    matched_phrases_count: int | None = None
    keywords_to_add: list[str] | None = None
    experience_examples_to_add: list[str] | None = None
    pros: list[str] | None = None
    cons: list[str] | None = None


class VacancyRead(BaseModel):
    vacancy_id: str
    title: str
    base_info: str
    content: str
    has_notified: bool
    related_resume: str | None
    score: float | None
    matched_phrases_count: int | None
    keywords_to_add: list[str] | None
    experience_examples_to_add: list[str] | None
    pros: list[str] | None
    cons: list[str] | None
    created_at: datetime
    updated_at: datetime
