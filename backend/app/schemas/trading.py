from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class PositionResponse(BaseModel):
    id: str
    pair: str
    side: str
    entry_price: float
    exit_price: Optional[float] = None
    amount: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    pnl_realized: Optional[float] = None
    pnl_unrealized: Optional[float] = None
    status: str
    is_paper: bool
    opened_at: datetime
    closed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    pair: str
    side: str
    type: str
    status: str
    amount: float
    price: Optional[float] = None
    avg_fill_price: Optional[float] = None
    filled_amount: Optional[float] = None
    commission: Optional[float] = None
    is_paper: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TradingModeRequest(BaseModel):
    mode: str  # "live" | "paper"


class TradingModeResponse(BaseModel):
    mode: str
