from pydantic import BaseModel
from typing import Optional


class ExchangeConfigRequest(BaseModel):
    api_key: str = ""
    api_secret: str = ""
    testnet: bool = True


class NotificationConfigRequest(BaseModel):
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    notify_on_signal: bool = True
    notify_on_order: bool = True
    notify_on_stop: bool = True
    notify_on_circuit_breaker: bool = True
    notify_on_error: bool = True


class SystemConfigRequest(BaseModel):
    paper_mode: bool = True
    timeframe: str = "15m"
    signal_interval_minutes: int = 15


class TestConnectionResponse(BaseModel):
    success: bool
    message: str
    balance: Optional[float] = None
