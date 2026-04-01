"""Клиент Ollama — основной класс OllamaService."""

import asyncio
from typing import TYPE_CHECKING

from ollama import AsyncClient

from app.utils.logger import get_logger
from app.utils.retry import retry

from .models import DetailedMatch, QuickMatch, VacancyScore
from .prompts import (
    DETAILED_MATCH_SYSTEM,
    DETAILED_MATCH_USER,
    QUICK_MATCH_SYSTEM,
    QUICK_MATCH_USER,
    SCORE_VACANCY_SYSTEM,
    SCORE_VACANCY_USER,
)

# Ollama обрабатывает запросы последовательно: параллельные вызовы возвращают 429.
# Семафор гарантирует, что в любой момент к модели идёт ровно 3 запроса,
# независимо от того, сколько pipeline-задач запущено одновременно.
_semaphore = asyncio.Semaphore(3)

if TYPE_CHECKING:
    from app.models.settings import Settings

logger = get_logger(__name__)


def _parse_technologies(technologies: list[dict]) -> str:
    """
    Преобразует список технологий из формата БД
    ``[{"name": "React", "score": 10}]`` в читаемый список для промпта.
    """

    if not technologies:
        return "(список технологий не указан)"

    lines = [
        f"- {t['name']} = {t['score']}/10"
        for t in technologies
        if "name" in t and "score" in t
    ]

    return "\n".join(lines) if lines else "(список технологий не указан)"


def _unwrap_json(content: str) -> str:
    """
    Убирает markdown-обёртку ```json ... ``` если модель вернула её вместо чистого JSON.
    """

    content = content.strip()

    if content.startswith("```"):
        content = content.split("\n", 1)[-1]
        content = content.rsplit("```", 1)[0]

    return content.strip()


class OllamaService:
    """
    Клиент для взаимодействия с Ollama LLM.

    Создаётся на каждый сеанс поиска/анализа — настройки читаются
    из ``Settings`` БД в момент создания.
    """

    def __init__(self, settings: "Settings") -> None:
        self._model = settings.ollama_model

        api_key = (settings.ollama_api_key or "").strip()
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._client = AsyncClient(host=settings.ollama_host, headers=headers)

        self._technologies = _parse_technologies(settings.technologies or [])

        # Дополнительные инструкции от пользователя для шага score_vacancy.
        llm_instructions = (settings.llm_instructions or "").strip()

        if llm_instructions:
            self._llm_instructions_section = (
                f"\n## Дополнительные инструкции от кандидата\n\n{llm_instructions}\n"
            )
        else:
            self._llm_instructions_section = ""

    async def score_vacancy(self, vacancy_text: str) -> VacancyScore:
        """
        Оценивает вакансию от 0 до 100 по технологиям, зарплате, репутации
        компании, бонусам, тону оформления и дополнительным инструкциям.
        """

        system_prompt_message = SCORE_VACANCY_SYSTEM.format(
            technologies=self._technologies,
            vacancy_text=vacancy_text,
            llm_instructions_section=self._llm_instructions_section,
        )

        user_prompt_message = SCORE_VACANCY_USER.format(
            vacancy_text=vacancy_text,
        )

        async with _semaphore:
            response = await retry(
                lambda: self._client.chat(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": system_prompt_message},
                        {"role": "user", "content": user_prompt_message},
                    ],
                    format=VacancyScore.model_json_schema(),
                    options={"temperature": 0},
                ),
                label="score_vacancy",
            )

        return VacancyScore.model_validate_json(_unwrap_json(response.message.content))

    async def quick_match(self, cv_text: str, vacancy_text: str) -> QuickMatch:
        """
        Быстро оценивает процент соответствия резюме и вакансии
        по технологиям, задачам и ключевым словам.
        """

        user_message = QUICK_MATCH_USER.format(
            cv_text=cv_text,
            vacancy_text=vacancy_text,
        )

        async with _semaphore:
            response = await retry(
                lambda: self._client.chat(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": QUICK_MATCH_SYSTEM},
                        {"role": "user", "content": user_message},
                    ],
                    format=QuickMatch.model_json_schema(),
                    options={"temperature": 0},
                ),
                label="quick_match",
            )

        return QuickMatch.model_validate_json(_unwrap_json(response.message.content))

    async def detailed_match(self, cv_text: str, vacancy_text: str) -> DetailedMatch:
        """
        Детально сравнивает резюме и вакансию: совпавшие и несовпавшие фразы,
        что добавить в резюме, итоговый скор, плюсы и минусы вакансии.

        Запускается только для вакансий с найденным подходящим резюме.
        """

        system_message = DETAILED_MATCH_SYSTEM.format(
            technologies=self._technologies,
        )

        user_message = DETAILED_MATCH_USER.format(
            cv_text=cv_text,
            vacancy_text=vacancy_text,
        )

        async with _semaphore:
            response = await retry(
                lambda: self._client.chat(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": system_message},
                        {"role": "user", "content": user_message},
                    ],
                    format=DetailedMatch.model_json_schema(),
                    options={"temperature": 0},
                ),
                label="detailed_match",
            )

        return DetailedMatch.model_validate_json(_unwrap_json(response.message.content))
