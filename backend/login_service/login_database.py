"""Async SQLAlchemy engine + per-request session for the login service's own database.

Mirrors backend/database.py (NullPool + SQLite WAL), but is configured from LoginSettings.
"""

from collections.abc import AsyncGenerator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from backend.login_service.login_config import login_settings

_IS_SQLITE = login_settings.LOGIN_DATABASE_URL.startswith("sqlite")

if _IS_SQLITE:
    # Each uvicorn worker / pod is a separate process sharing one file: no pooled connections.
    login_engine = create_async_engine(
        login_settings.LOGIN_DATABASE_URL,
        echo=login_settings.LOGIN_SQL_ECHO,
        poolclass=NullPool,
        connect_args={"timeout": 30},
    )

    @event.listens_for(login_engine.sync_engine, "connect")
    def _sqlite_on_connect(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=30000")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.close()
else:
    # e.g. Postgres: a regular pool is what you want.
    login_engine = create_async_engine(
        login_settings.LOGIN_DATABASE_URL,
        echo=login_settings.LOGIN_SQL_ECHO,
        pool_pre_ping=True,
    )

LoginSessionLocal = async_sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=login_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_login_db() -> AsyncGenerator[AsyncSession, None]:
    """One AsyncSession per request — never share across concurrent tasks."""
    async with LoginSessionLocal() as session:
        yield session
