from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models
from app.api.v1.router import router as api_v1_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.services import hh_search_service, scheduler


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)

    # Восстанавливаем незавершённые pipeline после перезапуска.
    # hh_search_service уже импортирован выше — SQLAlchemy-хуки зарегистрированы.
    await hh_search_service.recover_stuck_pipelines()

    # Запускаем планировщик поиска вакансий.
    scheduler.start_scheduler()

    yield

    # Корректно останавливаем планировщик при завершении.
    await scheduler.stop_scheduler()


application = FastAPI(
    title="PyHH API",
    description="Backend for the hh.ru vacancy tracker.",
    version="0.1.0",
    lifespan=lifespan,
)

application.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

application.include_router(api_v1_router, prefix=settings.api_v1_prefix)


@application.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
