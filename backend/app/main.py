import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

import app.models
from app.api.v1.router import router as api_v1_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.services import hh_search_service, scheduler


def _run_migrations() -> None:
    """Накатывает недостающие колонки для существующих БД."""
    with engine.connect() as conn:
        rows = conn.execute(text("PRAGMA table_info(vacancies)")).fetchall()
        existing = {row[1] for row in rows}

        if "is_archived" not in existing:
            conn.execute(
                text("ALTER TABLE vacancies ADD COLUMN is_archived BOOLEAN NOT NULL DEFAULT 0")
            )
            conn.commit()

        rows = conn.execute(text("PRAGMA table_info(settings)")).fetchall()
        existing = {row[1] for row in rows}

        if "ollama_api_key" not in existing:
            conn.execute(
                text("ALTER TABLE settings ADD COLUMN ollama_api_key VARCHAR NOT NULL DEFAULT ''")
            )
            conn.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _run_migrations()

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


_static_dir = os.environ.get("STATIC_DIR", "")

if _static_dir and Path(_static_dir).is_dir():
    application.mount("/", StaticFiles(directory=_static_dir, html=True), name="static")
