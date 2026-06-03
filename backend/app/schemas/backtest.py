from pydantic import BaseModel, Field
from typing import Optional


class BacktestConfigRequest(BaseModel):
    pairs: list[str]
    timeframe: str = "15m"
    start_date: str
    end_date: str
    initial_capital: float = Field(default=10000, ge=100)
    commission: float = Field(default=0.0004, ge=0)
    slippage_pct: float = Field(default=0.001, ge=0)
    wfa_enabled: bool = False
    wfa_n_windows: int = Field(default=12, ge=2)
    wfa_is_ratio: float = Field(default=0.7, ge=0.1, le=0.9)
    wfa_oos_ratio: float = Field(default=0.3, ge=0.1, le=0.9)
    monte_carlo_enabled: bool = False
    monte_carlo_iterations: int = Field(default=1000, ge=100)
    optimization_enabled: bool = False
    param_grid: Optional[dict] = None


class BacktestJobResponse(BaseModel):
    job_id: str
    status: str
    progress: int = 0


class BacktestResultResponse(BaseModel):
    job_id: str
    status: str
    metrics: Optional[dict] = None
    trades: Optional[list] = None
    equity_curve: Optional[list] = None
    wfa_windows: Optional[dict] = None
    montecarlo: Optional[dict] = None
    error: Optional[str] = None


class BacktestHistoryItem(BaseModel):
    id: str
    name: Optional[str] = None
    status: str
    progress: int
    created_at: str
