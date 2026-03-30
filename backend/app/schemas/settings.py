from datetime import datetime

from pydantic import BaseModel


class TechItem(BaseModel):
    name: str
    score: int | None = None


class SettingsRead(BaseModel):
    browser: dict
    telegram: dict
    hh: dict
    ollama: dict
    updated_at: datetime | None = None


class SettingsUpdate(BaseModel):
    browser: dict | None = None
    telegram: dict | None = None
    hh: dict | None = None
    ollama: dict | None = None
