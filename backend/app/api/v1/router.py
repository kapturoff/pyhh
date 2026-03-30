from fastapi import APIRouter

from app.api.v1.endpoints import resumes, settings, vacancies

router = APIRouter()

router.include_router(vacancies.router)
router.include_router(resumes.router)
router.include_router(settings.router)
