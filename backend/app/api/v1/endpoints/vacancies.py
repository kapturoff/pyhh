from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.common import StubResponse
from app.schemas.vacancy import VacancyCreate, VacancyRead, VacancyUpdate
from app.services import vacancy_service

router = APIRouter(prefix="/vacancies", tags=["vacancies"])


@router.get("", response_model=list[VacancyRead])
def list_vacancies(
    resume_id: str | None = Query(None, description="Filter by related resume_id"),
    has_notified: bool | None = Query(None),
    db: Session = Depends(get_db),
):
    return vacancy_service.list_vacancies(db, resume_id=resume_id, has_notified=has_notified)


@router.post("", response_model=VacancyRead, status_code=201)
def create_vacancy(payload: VacancyCreate, db: Session = Depends(get_db)):
    return vacancy_service.create_vacancy(db, payload)


# Stub routes must come before /{vacancy_id} to avoid being shadowed
@router.post("/sync", response_model=StubResponse)
def sync_vacancies():
    """Trigger synchronisation with hh.ru. Not yet implemented."""
    return StubResponse()


@router.get("/{vacancy_id}", response_model=VacancyRead)
def get_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    return vacancy_service.get_vacancy(db, vacancy_id)


@router.patch("/{vacancy_id}", response_model=VacancyRead)
def update_vacancy(vacancy_id: str, payload: VacancyUpdate, db: Session = Depends(get_db)):
    return vacancy_service.update_vacancy(db, vacancy_id, payload)


@router.delete("/{vacancy_id}", status_code=204)
def delete_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    vacancy_service.delete_vacancy(db, vacancy_id)


@router.post("/{vacancy_id}/evaluate", response_model=StubResponse)
def evaluate_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    """Run LLM-based evaluation for a vacancy. Not yet implemented."""
    vacancy_service.get_vacancy_or_404(vacancy_id, db)
    return StubResponse()


@router.post("/{vacancy_id}/notify", response_model=StubResponse)
def notify_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    """Send a Telegram notification for a vacancy. Not yet implemented."""
    vacancy_service.get_vacancy_or_404(vacancy_id, db)
    return StubResponse()
