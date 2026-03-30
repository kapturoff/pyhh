import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.models.vacancy import Vacancy
from app.schemas.resume import ResumeCreate, ResumeRead, ResumeSettings, ResumeUpdate


def get_resume_or_404(resume_id: str, db: Session) -> Resume:
    obj = db.query(Resume).filter(Resume.resume_id == resume_id).first()

    if obj is None:
        raise HTTPException(status_code=404, detail="Resume not found")

    return obj


def _matched_count(resume: Resume, db: Session) -> int:
    return db.query(Vacancy).filter(Vacancy.related_resume_id == resume.id).count()


def _to_read(obj: Resume, db: Session) -> ResumeRead:
    return ResumeRead(
        resume_id=obj.resume_id,
        name=obj.name,
        content=obj.content,
        is_imported=obj.is_imported,
        used_in_vacancy_search=obj.used_in_vacancy_search,
        settings=ResumeSettings(experience=obj.experience, work_type=obj.work_type or []),
        matched_vacancies_count=_matched_count(obj, db),
        created_at=obj.created_at,
        updated_at=obj.updated_at,
    )


def list_resumes(db: Session) -> list[ResumeRead]:
    resumes = db.query(Resume).order_by(Resume.created_at.desc()).all()
    return [_to_read(r, db) for r in resumes]


def create_resume(db: Session, payload: ResumeCreate) -> ResumeRead:
    obj = Resume(
        resume_id=str(uuid.uuid4()),
        name=payload.name,
        content=payload.content,
        is_imported=payload.is_imported,
        used_in_vacancy_search=payload.used_in_vacancy_search,
        experience=payload.settings.experience,
        work_type=payload.settings.work_type,
    )

    db.add(obj)
    db.commit()
    db.refresh(obj)

    return _to_read(obj, db)


def get_resume(db: Session, resume_id: str) -> ResumeRead:
    return _to_read(get_resume_or_404(resume_id, db), db)


def update_resume(db: Session, resume_id: str, payload: ResumeUpdate) -> ResumeRead:
    obj = get_resume_or_404(resume_id, db)

    if payload.name is not None:
        obj.name = payload.name

    if payload.content is not None:
        obj.content = payload.content

    if payload.is_imported is not None:
        obj.is_imported = payload.is_imported

    if payload.used_in_vacancy_search is not None:
        obj.used_in_vacancy_search = payload.used_in_vacancy_search

    if payload.settings is not None:
        obj.experience = payload.settings.experience
        obj.work_type = payload.settings.work_type

    db.commit()
    db.refresh(obj)

    return _to_read(obj, db)


def delete_resume(db: Session, resume_id: str) -> None:
    obj = get_resume_or_404(resume_id, db)
    db.delete(obj)
    db.commit()
