from datetime import datetime

from pydantic import BaseModel


class ResumeSettings(BaseModel):
    experience: str = ""
    work_type: list[str] = []


class ResumeCreate(BaseModel):
    name: str
    content: str = ""
    is_imported: bool = False
    used_in_vacancy_search: bool = True
    settings: ResumeSettings = ResumeSettings()


class ResumeUpdate(BaseModel):
    name: str | None = None
    content: str | None = None
    is_imported: bool | None = None
    used_in_vacancy_search: bool | None = None
    settings: ResumeSettings | None = None


class ResumeRead(BaseModel):
    resume_id: str
    name: str
    content: str
    is_imported: bool
    used_in_vacancy_search: bool
    settings: ResumeSettings
    matched_vacancies_count: int = 0
    created_at: datetime
    updated_at: datetime
