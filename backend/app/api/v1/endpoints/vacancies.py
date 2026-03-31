import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.vacancy import VacancyCreate, VacancyRead, VacancyUpdate
from app.services import hh_search_service, vacancy_service

router = APIRouter(prefix="/vacancies", tags=["vacancies"])


@router.get("", response_model=list[VacancyRead])
def list_vacancies(
    resume_id: str | None = Query(None, description="Filter by related resume_id"),
    has_notified: bool | None = Query(None),
    show_archived: bool = Query(False, description="Include archived vacancies"),
    only_with_score: bool | None = Query(None, description="Exclude vacancies without a score"),
    only_with_matches: bool | None = Query(
        None, description="Exclude vacancies without phrase matches"
    ),
    only_with_resume: bool | None = Query(
        None, description="Exclude vacancies without a linked resume"
    ),
    db: Session = Depends(get_db),
):
    return vacancy_service.list_vacancies(
        db,
        resume_id=resume_id,
        has_notified=has_notified,
        show_archived=show_archived,
        only_with_score=only_with_score,
        only_with_matches=only_with_matches,
        only_with_resume=only_with_resume,
    )


@router.post("", response_model=VacancyRead, status_code=201)
def create_vacancy(payload: VacancyCreate, db: Session = Depends(get_db)):
    return vacancy_service.create_vacancy(db, payload)


# Stub routes must come before /{vacancy_id} to avoid being shadowed.
@router.post("/sync")
def sync_vacancies():
    """
    Запускает немедленный поиск вакансий на hh.ru.
    Возвращает ``already_running`` если поиск уже выполняется.
    """

    started = hh_search_service.start_search()

    if not started:
        raise HTTPException(status_code=409, detail="Search is already running")

    return {"status": "started"}


@router.get("/{vacancy_id}", response_model=VacancyRead)
def get_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    return vacancy_service.get_vacancy(db, vacancy_id)


@router.patch("/{vacancy_id}", response_model=VacancyRead)
def update_vacancy(vacancy_id: str, payload: VacancyUpdate, db: Session = Depends(get_db)):
    return vacancy_service.update_vacancy(db, vacancy_id, payload)


@router.delete("/{vacancy_id}", status_code=204)
def delete_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    vacancy_service.delete_vacancy(db, vacancy_id)


@router.post("/{vacancy_id}/evaluate")
async def evaluate_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    """Перезапускает pipeline обработки вакансии с текущего шага."""

    obj = vacancy_service.get_vacancy_or_404(vacancy_id, db)

    asyncio.create_task(hh_search_service.run_pipeline(obj.id))

    return {"status": "pipeline_scheduled", "vacancy_id": vacancy_id}


@router.post("/{vacancy_id}/notify")
async def notify_vacancy(vacancy_id: str, db: Session = Depends(get_db)):
    """Принудительно переводит вакансию на шаг notify и отправляет уведомление."""

    obj = vacancy_service.get_vacancy_or_404(vacancy_id, db)

    asyncio.create_task(hh_search_service.run_pipeline(obj.id))

    return {"status": "notify_scheduled", "vacancy_id": vacancy_id}


@router.get("/search/status")
def get_search_status():
    """Возвращает текущий статус фонового поиска вакансий."""

    return hh_search_service.get_status()
