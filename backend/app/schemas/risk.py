from pydantic import BaseModel, Field
from typing import Optional


class RiskConfigRequest(BaseModel):
    max_portfolio_risk_pct: float = Field(default=2.0, ge=0, le=100)
    max_position_risk_pct: float = Field(default=0.5, ge=0, le=100)
    stop_loss_pct: float = Field(default=2.0, ge=0, le=100)
    max_open_positions: int = Field(default=10, ge=0)
    max_daily_loss_pct: float = Field(default=5.0, ge=0, le=100)
    max_drawdown_pct: float = Field(default=15.0, ge=0, le=100)
    leverage: int = Field(default=1, ge=1, le=125)
    min_risk_reward: float = Field(default=1.5, ge=1)


class RiskStatusResponse(BaseModel):
    circuit_breakers_active: list[str]
    open_positions: int
    daily_pnl: float
    current_drawdown_pct: float
    can_trade: bool


class CircuitBreakerAction(BaseModel):
    action: str  # "enable" | "disable" | "reset"
