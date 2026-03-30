from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.common import ImportStatusResponse, StartImportResponse
from app.schemas.resume import ResumeCreate, ResumeRead, ResumeUpdate
from app.services import hh_import_service, resume_service, settings_service

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.get("", response_model=list[ResumeRead])
def list_resumes(db: Session = Depends(get_db)):
    return resume_service.list_resumes(db)


@router.post("", response_model=ResumeRead, status_code=201)
def create_resume(payload: ResumeCreate, db: Session = Depends(get_db)):
    return resume_service.create_resume(db, payload)


# Эти маршруты определены до /{resume_id}, чтобы FastAPI не принял "import"
# за значение path-параметра.

@router.post("/import", response_model=StartImportResponse, status_code=202)
async def start_import(db: Session = Depends(get_db)):
    """Инициирует фоновую синхронизацию резюме с hh.ru через CDP-браузер."""
    settings = settings_service.get_or_create(db)
    cdp_url: str = settings.cdp_url

    started = hh_import_service.start_import(cdp_url)

    return StartImportResponse(status="started" if started else "already_running")


@router.get("/import/status", response_model=ImportStatusResponse)
def get_import_status():
    """Возвращает текущий статус задачи импорта."""
    return hh_import_service.get_status()


@router.get("/{resume_id}", response_model=ResumeRead)
def get_resume(resume_id: str, db: Session = Depends(get_db)):
    return resume_service.get_resume(db, resume_id)


@router.patch("/{resume_id}", response_model=ResumeRead)
def update_resume(resume_id: str, payload: ResumeUpdate, db: Session = Depends(get_db)):
    return resume_service.update_resume(db, resume_id, payload)


@router.delete("/{resume_id}", status_code=204)
def delete_resume(resume_id: str, db: Session = Depends(get_db)):
    resume_service.delete_resume(db, resume_id)
