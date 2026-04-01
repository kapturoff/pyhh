from sqlalchemy.orm import Session

from app.models.settings import Settings
from app.schemas.settings import SettingsRead, SettingsUpdate

_SETTINGS_ID = 1


def get_or_create(db: Session) -> Settings:
    obj = db.query(Settings).filter(Settings.id == _SETTINGS_ID).first()

    if obj is None:
        obj = Settings(id=_SETTINGS_ID)
        db.add(obj)
        db.commit()
        db.refresh(obj)

    return obj


def _to_read(obj: Settings) -> SettingsRead:
    return SettingsRead(
        browser={"cdp_url": obj.cdp_url},
        telegram={"bot_token": obj.telegram_bot_token, "chat_id": obj.telegram_chat_id},
        hh={"frequency": obj.hh_frequency, "min_score": obj.hh_min_score},
        ollama={
            "host": obj.ollama_host,
            "api_key": obj.ollama_api_key,
            "model": obj.ollama_model,
            "llm_instructions": obj.llm_instructions,
            "technologies": obj.technologies or [],
        },
        updated_at=obj.updated_at,
    )


def get_settings(db: Session) -> SettingsRead:
    return _to_read(get_or_create(db))


def update_settings(db: Session, payload: SettingsUpdate) -> SettingsRead:
    obj = get_or_create(db)

    if payload.browser is not None:
        if "cdp_url" in payload.browser:
            obj.cdp_url = payload.browser["cdp_url"]

    if payload.telegram is not None:
        if "bot_token" in payload.telegram:
            obj.telegram_bot_token = payload.telegram["bot_token"]
        if "chat_id" in payload.telegram:
            obj.telegram_chat_id = payload.telegram["chat_id"]

    if payload.hh is not None:
        if "frequency" in payload.hh:
            obj.hh_frequency = int(payload.hh["frequency"])
        if "min_score" in payload.hh:
            obj.hh_min_score = max(0, min(100, int(payload.hh["min_score"])))

    if payload.ollama is not None:
        if "host" in payload.ollama:
            obj.ollama_host = payload.ollama["host"]
        if "api_key" in payload.ollama:
            obj.ollama_api_key = payload.ollama["api_key"]
        if "model" in payload.ollama:
            obj.ollama_model = payload.ollama["model"]
        if "llm_instructions" in payload.ollama:
            obj.llm_instructions = payload.ollama["llm_instructions"]
        if "technologies" in payload.ollama:
            obj.technologies = payload.ollama["technologies"]

    db.commit()
    db.refresh(obj)

    return _to_read(obj)
