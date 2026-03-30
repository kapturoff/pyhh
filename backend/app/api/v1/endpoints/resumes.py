from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.common import StubResponse
from app.schemas.resume import ResumeCreate, ResumeRead, ResumeUpdate
from app.services import resume_service

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.get("", response_model=list[ResumeRead])
def list_resumes(db: Session = Depends(get_db)):
    return resume_service.list_resumes(db)


@router.post("", response_model=ResumeRead, status_code=201)
def create_resume(payload: ResumeCreate, db: Session = Depends(get_db)):
    return resume_service.create_resume(db, payload)


@router.get("/{resume_id}", response_model=ResumeRead)
def get_resume(resume_id: str, db: Session = Depends(get_db)):
    return resume_service.get_resume(db, resume_id)


@router.patch("/{resume_id}", response_model=ResumeRead)
def update_resume(resume_id: str, payload: ResumeUpdate, db: Session = Depends(get_db)):
    return resume_service.update_resume(db, resume_id, payload)


@router.delete("/{resume_id}", status_code=204)
def delete_resume(resume_id: str, db: Session = Depends(get_db)):
    resume_service.delete_resume(db, resume_id)


@router.post("/{resume_id}/import", response_model=StubResponse)
def import_resume(resume_id: str, db: Session = Depends(get_db)):
    """Import / refresh resume content from hh.ru. Not yet implemented."""
    resume_service.get_resume_or_404(resume_id, db)
    return StubResponse()
