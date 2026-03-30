from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.common import StubResponse
from app.schemas.settings import SettingsRead, SettingsUpdate
from app.services import settings_service

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=SettingsRead)
def get_settings(db: Session = Depends(get_db)):
    return settings_service.get_settings(db)


@router.put("", response_model=SettingsRead)
def update_settings(payload: SettingsUpdate, db: Session = Depends(get_db)):
    return settings_service.update_settings(db, payload)


@router.post("/telegram/test", response_model=StubResponse)
def test_telegram():
    """Send a test Telegram message. Not yet implemented."""
    return StubResponse()


@router.post("/ollama/test", response_model=StubResponse)
def test_ollama():
    """Check connectivity to the Ollama server. Not yet implemented."""
    return StubResponse()


@router.post("/browser/test", response_model=StubResponse)
def test_browser():
    """Check connectivity to the browser via CDP. Not yet implemented."""
    return StubResponse()
