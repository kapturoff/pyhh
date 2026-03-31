from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings

# NullPool отключает пул соединений: каждая сессия создаёт и закрывает
# своё SQLite-соединение независимо. Это устраняет исчерпание QueuePool
# при множестве параллельных asyncio-задач (pipeline, планировщик и пр.).
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
    poolclass=NullPool,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
