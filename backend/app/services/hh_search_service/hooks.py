"""SQLAlchemy-хуки для автоматического запуска pipeline вакансий.

Модуль регистрирует два глобальных события на уровне Session:
  - ``before_flush``  — запоминает ссылки на новые объекты Vacancy
  - ``after_commit``  — после фиксации транзакции планирует asyncio-задачу

Хуки срабатывают для ЛЮБОЙ сессии, независимо от того, через какой слой
(API, поисковый сервис, тесты) была создана вакансия.

Модуль импортируется из ``__init__.py`` пакета, что обеспечивает
регистрацию событий при первом импорте ``hh_search_service``.
"""

import asyncio
from app.utils.logger import get_logger

from sqlalchemy import event
from sqlalchemy.orm import Session

from app.models.vacancy import Vacancy
from .pipeline import run_pipeline

logger = get_logger(__name__)


@event.listens_for(Session, "before_flush")
def _track_new_vacancies(session: Session, flush_context, instances) -> None:
    """
    До flush'а сохраняем ссылки на новые объекты Vacancy в info-словаре сессии.

    Используем ``before_flush`` (а не ``after_flush``), потому что к моменту
    вызова ``after_flush`` сессия уже переносит объекты из ``session.new``
    в ``identity_map``, и множество ``session.new`` может оказаться пустым.
    После самого flush'а autoincrement-ID будут присвоены — читаем их в ``after_commit``.
    """

    new_vacancies: list[Vacancy] = session.info.setdefault("pending_vacancy_objects", [])

    for obj in session.new:
        if isinstance(obj, Vacancy):
            new_vacancies.append(obj)


@event.listens_for(Session, "after_commit")
def _schedule_pipelines_after_commit(session: Session) -> None:
    """
    После успешного commit'а планируем asyncio-задачи pipeline.

    К этому моменту транзакция закоммичена — новые сессии внутри ``run_pipeline``
    гарантированно увидят запись в БД, и autoincrement-ID уже присвоены.
    """

    objects: list[Vacancy] = session.info.pop("pending_vacancy_objects", [])
    ids = [obj.id for obj in objects if obj.id is not None]

    if not ids:
        return

    try:
        loop = asyncio.get_event_loop()

        if loop.is_running():
            for vacancy_id in ids:
                loop.create_task(run_pipeline(vacancy_id))

    except RuntimeError:
        logger.debug("Event loop недоступен — pipeline будет запущен при recovery")
