from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from library_catalog.core.config import settings


class Base(DeclarativeBase):
    """Базовый класс для всех SQLAlchemy ORM-моделей."""

    pass


engine = create_async_engine(
    settings.database_url_str,
    pool_size=settings.database_pool_size,
    echo=settings.debug,
)

async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency для получения асинхронной сессии БД на время запроса."""
    async with async_session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Проверить подключение к базе данных при инициализации приложения."""
    await check_db_connections()


async def check_db_connections() -> bool:
    """Выполнить тестовый запрос SELECT 1 для проверки доступности БД."""
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return True


async def dispose_engine() -> None:
    """Закрыть пул соединений SQLAlchemy при остановке приложения."""
    await engine.dispose()
