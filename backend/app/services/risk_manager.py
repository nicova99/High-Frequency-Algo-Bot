from dataclasses import dataclass, field, asdict
from typing import Optional
from loguru import logger


@dataclass
class RiskConfig:
    max_portfolio_risk_pct: float = 2.0
    max_position_risk_pct: float = 0.5
    stop_loss_pct: float = 2.0
    max_open_positions: int = 10
    max_daily_loss_pct: float = 5.0
    max_drawdown_pct: float = 15.0
    leverage: int = 1
    min_risk_reward: float = 1.5


class CircuitBreakers:
    def __init__(self):
        self.daily_loss_triggered = False
        self.drawdown_triggered = False
        self.volatility_triggered = False
        self.connectivity_triggered = False

    @property
    def any_active(self) -> bool:
        return any([
            self.daily_loss_triggered,
            self.drawdown_triggered,
            self.volatility_triggered,
            self.connectivity_triggered,
        ])

    def reset_all(self):
        self.daily_loss_triggered = False
        self.drawdown_triggered = False
        self.volatility_triggered = False
        self.connectivity_triggered = False


class RiskManager:
    def __init__(self, config: Optional[RiskConfig] = None):
        self.config = config or RiskConfig()
        self.circuit_breakers = CircuitBreakers()
        self.daily_pnl: float = 0.0
        self.peak_equity: float = 0.0
        self.current_equity: float = 0.0
        self.open_positions_count: int = 0

    def update_config(self, config: RiskConfig):
        self.config = config
        logger.info("Risk config updated")

    def update_state(self, daily_pnl: float, equity: float, peak_equity: float, open_positions: int):
        self.daily_pnl = daily_pnl
        self.current_equity = equity
        self.peak_equity = max(peak_equity, equity)
        self.open_positions_count = open_positions

    def check_circuit_breakers(self) -> list[str]:
        active = []
        if self.config.max_daily_loss_pct > 0:
            daily_loss_pct = abs(self.daily_pnl) / max(self.current_equity, 1) * 100
            if self.daily_pnl < 0 and daily_loss_pct >= self.config.max_daily_loss_pct:
                self.circuit_breakers.daily_loss_triggered = True
                active.append(f"Daily loss limit ({self.config.max_daily_loss_pct}%) reached")
                logger.warning(f"CIRCUIT BREAKER: {active[-1]}")

        if self.config.max_drawdown_pct > 0 and self.peak_equity > 0:
            dd_pct = (self.peak_equity - self.current_equity) / self.peak_equity * 100
            if dd_pct >= self.config.max_drawdown_pct:
                self.circuit_breakers.drawdown_triggered = True
                active.append(f"Max drawdown ({self.config.max_drawdown_pct}%) reached")
                logger.warning(f"CIRCUIT BREAKER: {active[-1]}")

        return active

    def can_open_position(self, pair: str, open_pairs: list[str]) -> tuple[bool, str]:
        breakers = self.check_circuit_breakers()
        if breakers:
            return False, f"Circuit breaker active: {breakers[0]}"

        if self.open_positions_count >= self.config.max_open_positions:
            return False, f"Max open positions ({self.config.max_open_positions}) reached"

        if pair in open_pairs:
            return False, "Position already open for this pair"

        return True, "ok"

    def calculate_position_size(
        self,
        entry_price: float,
        stop_loss_price: float,
        portfolio_value: float,
        atr_value: Optional[float] = None,
    ) -> float:
        risk_amount = portfolio_value * (self.config.max_position_risk_pct / 100)
        stop_distance = abs(entry_price - stop_loss_price)
        if stop_distance == 0:
            stop_distance = entry_price * (self.config.stop_loss_pct / 100)

        if atr_value and atr_value > 0:
            atr_stop = atr_value * 2
            stop_distance = max(stop_distance, atr_stop)

        position_size = risk_amount / stop_distance
        max_size = portfolio_value * 0.20
        position_size = min(position_size, max_size)

        if self.config.leverage > 1:
            position_size *= self.config.leverage

        return round(position_size, 8)

    def validate_order(self, entry_price: float, stop_loss_price: float, take_profit_price: Optional[float] = None) -> tuple[bool, str]:
        if self.config.min_risk_reward > 0 and take_profit_price:
            risk = abs(entry_price - stop_loss_price)
            reward = abs(take_profit_price - entry_price)
            if risk > 0 and (reward / risk) < self.config.min_risk_reward:
                return False, f"Risk/reward {reward/risk:.2f} < minimum {self.config.min_risk_reward}"

        return True, "ok"

    def get_config_dict(self) -> dict:
        return asdict(self.config)
