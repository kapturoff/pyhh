# Import all models so Base.metadata is populated before create_all() is called.
from app.models.resume import Resume
from app.models.vacancy import Vacancy
from app.models.settings import Settings

__all__ = ["Resume", "Settings", "Vacancy"]
