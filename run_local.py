"""
AlgoBot - Local Development Launcher
Double-click to start without Docker (uses SQLite).
"""

import os
import sys
import asyncio
import webbrowser
from pathlib import Path

os.chdir(Path(__file__).parent)
sys.path.insert(0, str(Path(__file__).parent / "backend"))

# --- Patch PostgreSQL types for SQLite compatibility ---
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB as PG_JSONB
from sqlalchemy.ext.compiler import compiles


@compiles(PG_JSONB, "sqlite")
def _jsonb_sqlite(element, compiler, **kw):
    return "TEXT"


@compiles(PG_UUID, "sqlite")
def _uuid_sqlite(element, compiler, **kw):
    return "VARCHAR(32)"


# --- Override connection strings for local SQLite ---
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./algobot_local.db"
os.environ["REDIS_URL"] = ""
os.environ["ENVIRONMENT"] = "development"
os.environ["PAPER_MODE"] = "true"

# --- Import app AFTER env is configured ---
from app.config import settings
from app.models.base import Base
from app.database import engine
from app.main import app

from loguru import logger

logger.remove()
logger.add(sys.stdout, level="DEBUG",
           format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>")
logger.add("logs/algobot_local.log", rotation="10 MB", level="DEBUG")


async def init_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database ready: algobot_local.db (SQLite)")


def setup_scheduler():
    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
        from apscheduler.triggers.interval import IntervalTrigger
    except ImportError:
        logger.warning("apscheduler not installed (pip install apscheduler), background tasks disabled")
        return None

    scheduler = AsyncIOScheduler()

    async def job(name):
        logger.debug(f"[Scheduler] {name}")

    for job_id, name, mins in [
        ("fetch_data", "Fetch market data", 15),
        ("calc_signals", "Calculate signals", 5),
        ("snapshot", "Portfolio snapshot", 60),
    ]:
        scheduler.add_job(lambda n=name: asyncio.create_task(job(n)), IntervalTrigger(minutes=mins), id=job_id)

    scheduler.start()
    logger.info("Scheduler started (APScheduler)")
    return scheduler


async def main():
    print()
    print("  +----------------------------------------------+")
    print("  |           AlgoBot - Local Mode               |")
    print("  |                                              |")
    print("  |  Backend API:  http://localhost:8000         |")
    print("  |  API Docs:     http://localhost:8000/docs    |")
    print("  |  Frontend:     http://localhost:3000         |")
    print("  +----------------------------------------------+")
    print()

    await init_database()
    scheduler = setup_scheduler()
    webbrowser.open("http://localhost:8000/docs")

    import uvicorn
    config = uvicorn.Config("app.main:app", host="127.0.0.1", port=8000, log_level="info")
    server = uvicorn.Server(config)
    await server.serve()

    if scheduler:
        scheduler.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
