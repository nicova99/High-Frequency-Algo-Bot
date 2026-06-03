from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CandleResponse(BaseModel):
    pair: str
    timeframe: str
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

    model_config = {"from_attributes": True}


class DataStatus(BaseModel):
    exchange: str
    connected: bool
    active_pairs: int
    last_update: Optional[datetime] = None


class RefreshRequest(BaseModel):
    days_back: int = 30
