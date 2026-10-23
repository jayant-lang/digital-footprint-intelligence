import logging
import socket
from typing import AsyncGenerator
from urllib.parse import urlparse
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base
from app.core.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()

def is_db_reachable(db_url: str) -> bool:
    """Probes if the database host and port are listening before connecting."""
    if "sqlite" in db_url:
        return True
    try:
        parsed = urlparse(db_url)
        host = parsed.hostname or "localhost"
        port = parsed.port or 5432
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except Exception:
        return False

# Initialize target engine
if is_db_reachable(settings.DATABASE_URL):
    logger.info(f"Target database reachable: {settings.DATABASE_URL}")
    active_url = settings.DATABASE_URL
    engine = create_async_engine(
        active_url,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        echo=False,
    )
else:
    logger.warning("PostgreSQL unreachable. Activating SQLite async engine.")
    active_url = settings.FALLBACK_SQLITE_URL
    engine = create_async_engine(active_url, echo=False)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def init_db():
    global engine, AsyncSessionLocal
    from sqlalchemy import text
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for col in ["email_intelligence", "footprint_accounts", "org_verification"]:
            try:
                await conn.execute(text(f"ALTER TABLE candidate_persons ADD COLUMN {col} JSON"))
            except Exception:
                pass
    logger.info(f"Database schema initialized on {engine.url}")
