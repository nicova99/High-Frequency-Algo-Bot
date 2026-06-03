from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class StrategyConfigRequest(BaseModel):
    name: str = "MeanReversion_MA50_RSI2"
    timeframe: str = "15m"
    ma_period: int = Field(default=50, ge=1)
    rsi_period: int = Field(default=2, ge=1)
    rsi_entry: int = Field(default=30, ge=1, le=100)
    rsi_exit: int = Field(default=65, ge=1, le=100)
    require_above_ma: bool = True
    min_volume_usdt: float = Field(default=1_000_000, ge=0)
    blacklist: list[str] = []
    entry_type: str = "market"
    exit_type: str = "market"


class SignalResponse(BaseModel):
    id: str
    pair: str
    signal_type: str
    price: float
    rsi_value: float
    ma_value: float
    confidence: float
    acted_upon: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class StrategyConfigResponse(BaseModel):
    config: StrategyConfigRequest
