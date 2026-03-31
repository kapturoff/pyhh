"""Pydantic-модели для структурированных ответов Ollama LLM."""

from pydantic import BaseModel, Field, field_validator


def _to_int(v: object) -> int:
    """Округляет float до int; пропускает остальные типы без изменений."""

    if isinstance(v, float):
        return round(v)

    return v  # type: ignore[return-value]


class VacancyScore(BaseModel):
    """Результат общей оценки вакансии."""

    score: int = Field(ge=0, le=100, description="Итоговая оценка вакансии от 0 до 100")
    reasoning: str = Field(description="Краткое обоснование выставленной оценки")
    technology_score: int = Field(ge=0, le=100, description="Оценка по технологиям (0-100)")
    salary_score: int = Field(ge=0, le=100, description="Оценка по зарплате (0-100); 50 если не указана")
    company_score: int = Field(ge=0, le=100, description="Оценка компании по репутации (0-100)")
    tone_score: int = Field(ge=0, le=100, description="Оценка тона и оформления вакансии (0-100)")
    benefits_score: int = Field(ge=0, le=100, description="Оценка бонусов и условий (0-100); 50 если не указаны")

    @field_validator(
        "score", "technology_score", "salary_score", "company_score", "tone_score", "benefits_score",
        mode="before",
    )
    @classmethod
    def round_scores(cls, v: object) -> int:
        return _to_int(v)


class QuickMatch(BaseModel):
    """Быстрая оценка совпадения резюме и вакансии."""

    match_percentage: int = Field(
        ge=0,
        le=100,
        description="Процент соответствия резюме вакансии по технологиям, задачам и ключевым словам",
    )

    @field_validator("match_percentage", mode="before")
    @classmethod
    def round_percentage(cls, v: object) -> int:
        return _to_int(v)


class DetailedMatch(BaseModel):
    """Детальный разбор соответствия резюме и вакансии."""

    matched_phrases_count: int = Field(
        ge=0,
        description="Количество фраз/навыков из вакансии, которые нашлись в резюме (точное совпадение)",
    )
    unmatched_phrases_count: int = Field(
        ge=0,
        description="Количество требований вакансии, которых нет в резюме (точное совпадение)",
    )
    keywords_to_add: list[str] = Field(
        description="Ключевые слова из вакансии, которые стоит добавить в резюме (может быть пустым)",
    )
    experience_examples_to_add: list[str] = Field(
        description="Конкретные примеры из опыта, которые стоит описать в резюме (может быть пустым)",
    )
    score: int = Field(ge=0, le=100, description="Итоговая оценка соответствия резюме вакансии (0-100)")
    pros: list[str] = Field(min_length=2, max_length=4, description="Плюсы вакансии (2-4 пункта)")
    cons: list[str] = Field(min_length=2, max_length=4, description="Минусы вакансии (2-4 пункта)")

    @field_validator("score", "matched_phrases_count", "unmatched_phrases_count", mode="before")
    @classmethod
    def round_counts(cls, v: object) -> int:
        return _to_int(v)
