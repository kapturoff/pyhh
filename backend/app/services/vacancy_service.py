import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.models.vacancy import Vacancy
from app.schemas.vacancy import VacancyCreate, VacancyRead, VacancyUpdate


def get_vacancy_or_404(vacancy_id: str, db: Session) -> Vacancy:
    obj = db.query(Vacancy).filter(Vacancy.vacancy_id == vacancy_id).first()

    if obj is None:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    return obj


def _resolve_resume(resume_id: str | None, db: Session) -> Resume | None:
    if resume_id is None:
        return None

    resume = db.query(Resume).filter(Resume.resume_id == resume_id).first()

    if resume is None:
        raise HTTPException(status_code=404, detail=f"Resume '{resume_id}' not found")

    return resume


def _to_read(obj: Vacancy) -> VacancyRead:
    related_resume: str | None = None

    if obj.related_resume_obj is not None:
        related_resume = obj.related_resume_obj.resume_id

    return VacancyRead(
        vacancy_id=obj.vacancy_id,
        title=obj.title,
        base_info=obj.base_info,
        content=obj.content,
        status=obj.status,
        has_notified=obj.has_notified,
        is_archived=obj.is_archived,
        related_resume=related_resume,
        score=obj.score,
        matched_phrases_count=obj.matched_phrases_count,
        unmatched_phrases_count=obj.unmatched_phrases_count,
        keywords_to_add=obj.keywords_to_add,
        experience_examples_to_add=obj.experience_examples_to_add,
        pros=obj.pros,
        cons=obj.cons,
        created_at=obj.created_at,
        updated_at=obj.updated_at,
    )


def list_vacancies(
    db: Session,
    resume_id: str | None = None,
    has_notified: bool | None = None,
    show_archived: bool = False,
    only_with_score: bool | None = None,
    only_with_matches: bool | None = None,
    only_with_resume: bool | None = None,
) -> list[VacancyRead]:
    q = db.query(Vacancy)

    if not show_archived:
        q = q.filter(Vacancy.is_archived == False)  # noqa: E712

    if resume_id is not None:
        resume = db.query(Resume).filter(Resume.resume_id == resume_id).first()
        q = q.filter(Vacancy.related_resume_id == (resume.id if resume else -1))

    if has_notified is not None:
        q = q.filter(Vacancy.has_notified == has_notified)

    if only_with_score:
        q = q.filter(Vacancy.score.is_not(None))

    if only_with_matches:
        q = q.filter(Vacancy.matched_phrases_count.is_not(None))

    if only_with_resume:
        q = q.filter(Vacancy.related_resume_id.is_not(None))

    return [_to_read(v) for v in q.order_by(Vacancy.created_at.desc()).all()]


def create_vacancy(db: Session, payload: VacancyCreate) -> VacancyRead:
    resume = _resolve_resume(payload.related_resume, db)

    obj = Vacancy(
        vacancy_id=str(uuid.uuid4()),
        title=payload.title,
        base_info=payload.base_info,
        content=payload.content,
        status=payload.status,
        has_notified=payload.has_notified,
        related_resume_id=resume.id if resume else None,
        score=payload.score,
        matched_phrases_count=payload.matched_phrases_count,
        unmatched_phrases_count=payload.unmatched_phrases_count,
        keywords_to_add=payload.keywords_to_add,
        experience_examples_to_add=payload.experience_examples_to_add,
        pros=payload.pros,
        cons=payload.cons,
    )

    db.add(obj)
    db.commit()
    db.refresh(obj)

    return _to_read(obj)


def get_vacancy(db: Session, vacancy_id: str) -> VacancyRead:
    return _to_read(get_vacancy_or_404(vacancy_id, db))


def update_vacancy(db: Session, vacancy_id: str, payload: VacancyUpdate) -> VacancyRead:
    obj = get_vacancy_or_404(vacancy_id, db)

    if payload.title is not None:
        obj.title = payload.title

    if payload.base_info is not None:
        obj.base_info = payload.base_info

    if payload.content is not None:
        obj.content = payload.content

    if payload.has_notified is not None:
        obj.has_notified = payload.has_notified

    if payload.is_archived is not None:
        obj.is_archived = payload.is_archived

    if payload.related_resume is not None:
        resume = _resolve_resume(payload.related_resume, db)
        obj.related_resume_id = resume.id if resume else None
    elif "related_resume" in payload.model_fields_set and payload.related_resume is None:
        obj.related_resume_id = None

    if payload.score is not None:
        obj.score = payload.score

    if payload.status is not None:
        obj.status = payload.status

    if payload.matched_phrases_count is not None:
        obj.matched_phrases_count = payload.matched_phrases_count

    if payload.unmatched_phrases_count is not None:
        obj.unmatched_phrases_count = payload.unmatched_phrases_count

    if payload.keywords_to_add is not None:
        obj.keywords_to_add = payload.keywords_to_add

    if payload.experience_examples_to_add is not None:
        obj.experience_examples_to_add = payload.experience_examples_to_add

    if payload.pros is not None:
        obj.pros = payload.pros

    if payload.cons is not None:
        obj.cons = payload.cons

    db.commit()
    db.refresh(obj)

    return _to_read(obj)


def delete_vacancy(db: Session, vacancy_id: str) -> None:
    obj = get_vacancy_or_404(vacancy_id, db)
    db.delete(obj)
    db.commit()
