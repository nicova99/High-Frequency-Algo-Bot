from celery import Celery
from celery.schedules import crontab
from loguru import logger

from app.config import settings

celery_app = Celery(
    "algobot",
    broker=settings.redis_url,
    backend=settings.redis_url,
)


@celery_app.task(name="fetch_market_data")
def fetch_market_data():
    logger.info("Fetching market data task started")
    return {"status": "completed", "pairs_updated": 0}


@celery_app.task(name="refresh_all_pairs")
def refresh_all_pairs():
    logger.info("Refreshing all pairs")
    return {"status": "completed"}


celery_app.conf.beat_schedule = {
    "fetch-market-data-15min": {
        "task": "fetch_market_data",
        "schedule": crontab(minute="*/15"),
    },
    "refresh-all-pairs-4h": {
        "task": "refresh_all_pairs",
        "schedule": crontab(minute="0", hour="*/4"),
    },
}

celery_app.conf.timezone = "UTC"
