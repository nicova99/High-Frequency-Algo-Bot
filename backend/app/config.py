from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://algobot:password@postgres:5432/algobot"
    redis_url: str = "redis://redis:6379/0"
    api_secret_key: str = "change-me"
    encryption_key: str = "change-me"
    binance_api_key: Optional[str] = None
    binance_api_secret: Optional[str] = None
    bybit_api_key: Optional[str] = None
    bybit_api_secret: Optional[str] = None
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    environment: str = "development"
    log_level: str = "INFO"
    paper_mode: bool = True

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
