import logging
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from app.core.config import DATABASE_URL
from app.database.seed import seed_database

logger = logging.getLogger(__name__)

def _normalize_sync_url(url: str) -> str:
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    return url

def _normalize_async_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql+psycopg2://"):
        return url.replace("postgresql+psycopg2://", "postgresql+psycopg://", 1)
    return url

# Синхронный engine используется только для создания таблиц и синхронного seed.
sync_engine = create_engine(_normalize_sync_url(DATABASE_URL), echo=False, pool_pre_ping=True)

# Все запросы API работают через асинхронный engine и AsyncSession.
async_engine = create_async_engine(_normalize_async_url(DATABASE_URL), echo=False, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_db():
    """Выдаёт отдельную асинхронную сессию на время одного HTTP-запроса."""
    async with AsyncSessionLocal() as session:
        yield session

def initialize_database():
    """
    Создаёт таблицы и запускает существующее синхронное заполнение БД.
    Seed остаётся синхронным, поскольку это стартовая служебная операция,
    а все HTTP-методы и операции контроллеров выполняются асинхронно.
    """
    SQLModel.metadata.create_all(sync_engine)
    with Session(sync_engine) as session:
        seed_database(session)
    logger.info("Таблицы БД созданы/проверены")
