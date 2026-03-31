"""Построение URL поиска вакансий на hh.ru.

Параметры фильтрации берутся из полей конкретного резюме,
чтобы у каждого резюме могли быть свои настройки поиска.
"""

from urllib.parse import urlencode

from app.models.resume import Resume

# ── Маппинг значений полей резюме → параметры URL hh.ru ──────────────────────

# Resume.experience → experience=
_EXPERIENCE_MAP: dict[str, str] = {
    "Нет опыта": "noExperience",
    "От 1 года до 3 лет": "between1And3",
    "От 3 до 6 лет": "between3And6",
    "Более 6 лет": "moreThan6",
}

# Элементы Resume.work_type → work_format=
_FORMAT_MAP: dict[str, str] = {
    "Удалённо": "REMOTE",
    "В офисе": "ON_SITE",
    "На месте работодателя": "ON_SITE",
    "Гибрид": "HYBRID",
}

# Базовые параметры: последние сутки, сортировка по дате публикации.
_BASE_QUERY_ENTRIES: list[tuple[str, str]] = [
    ("enable_snippets", "true"),
    ("ored_clusters", "true"),
    ("search_period", "1"),
    ("order_by", "publication_time"),
    ("forceFiltersSaving", "true"),
]

_BASE_SEARCH_URL = "https://hh.ru/search/vacancy"


def build_search_url(resume: Resume) -> str:
    """
    Строит URL поиска вакансий на hh.ru для конкретного резюме.

    Параметр ``resume`` передаёт hh.ru ID резюме, чтобы площадка
    ранжировала результаты с учётом профиля кандидата.
    """

    query_entries = _BASE_QUERY_ENTRIES.copy()

    # Желаемый уровень опыта.
    if resume.experience and resume.experience in _EXPERIENCE_MAP:
        query_entries.append(("experience", _EXPERIENCE_MAP[resume.experience]))

    # Желаемые форматы занятости (может быть несколько).
    for work_type in (resume.work_type or []):
        if work_type in _FORMAT_MAP:
            query_entries.append(("work_format", _FORMAT_MAP[work_type]))

    # ID резюме на hh.ru — для ранжирования.
    query_entries.append(("resume", resume.resume_id))

    return f"{_BASE_SEARCH_URL}?{urlencode(query_entries)}"
