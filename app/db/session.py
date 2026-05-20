from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    AsyncEngine,
    create_async_engine,
    async_sessionmaker
)

from app.core.config import settings

engine: AsyncEngine = create_async_engine(
    url=settings.postgres.db_url,
    echo=settings.postgres.echo,
    pool_size=settings.postgres.pool_size,
    pool_pre_ping=settings.postgres.pool_pre_ping,
    max_overflow=settings.postgres.max_overflow,
)

session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    autoflush=settings.postgres.autoflush,
    expire_on_commit=settings.postgres.expire_on_commit,
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as session:
        yield session
