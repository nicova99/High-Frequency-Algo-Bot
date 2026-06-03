from pydantic import BaseModel
from typing import Optional


class AnalyticsSummaryResponse(BaseModel):
    total_return: float
    cagr: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    recovery_factor: float
    win_rate: float
    profit_factor: float
    avg_win_loss: float
    expectancy: float
    total_trades: int
    avg_trade_duration_hours: float


class EquityCurvePoint(BaseModel):
    ts: str
    equity: float


class MonthlyReturn(BaseModel):
    month: str
    return_pct: float


class PairPerformance(BaseModel):
    pair: str
    trades: int
    pnl: float
    wins: int
    losses: int
