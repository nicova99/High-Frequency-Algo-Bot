import pytest
from app.services.risk_manager import RiskManager, RiskConfig


def test_risk_config_defaults():
    cfg = RiskConfig()
    assert cfg.max_portfolio_risk_pct == 2.0
    assert cfg.max_open_positions == 10


def test_can_open_position():
    rm = RiskManager()
    ok, msg = rm.can_open_position("BTC/USDT:USDT", [])
    assert ok
    assert msg == "ok"


def test_cannot_open_when_max_reached():
    rm = RiskManager()
    rm.open_positions_count = 10
    ok, msg = rm.can_open_position("BTC/USDT:USDT", [])
    assert not ok
    assert "max" in msg.lower()


def test_cannot_open_duplicate_pair():
    rm = RiskManager()
    ok, msg = rm.can_open_position("BTC/USDT:USDT", ["BTC/USDT:USDT"])
    assert not ok
    assert "already" in msg.lower()


def test_position_size():
    rm = RiskManager()
    size = rm.calculate_position_size(
        entry_price=50000,
        stop_loss_price=49000,
        portfolio_value=10000,
    )
    assert size > 0
    max_size = 10000 * 0.20
    assert size <= max_size


def test_daily_loss_circuit_breaker():
    rm = RiskManager()
    rm.update_state(daily_pnl=-600, equity=10000, peak_equity=10000, open_positions=0)
    breakers = rm.check_circuit_breakers()
    assert len(breakers) > 0
    assert "loss" in breakers[0].lower()
