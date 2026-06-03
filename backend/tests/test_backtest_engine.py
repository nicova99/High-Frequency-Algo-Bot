import pytest
from app.services.backtest_engine import BacktestEngine, BacktestConfig, BacktestMetrics


def test_backtest_metrics_empty():
    engine = BacktestEngine()
    metrics = engine._calculate_metrics([], 10000)
    assert metrics.total_trades == 0
    assert metrics.total_return == 0


def test_backtest_metrics_with_trades():
    engine = BacktestEngine()
    trades = [
        {"pnl": 100, "pair": "BTC/USDT:USDT", "entry_price": 50000, "exit_price": 50100,
         "amount": 1, "commission": 0.5, "entry_time": "2024-01-01T00:00:00", "exit_time": "2024-01-02T00:00:00"},
        {"pnl": -50, "pair": "ETH/USDT:USDT", "entry_price": 3000, "exit_price": 2950,
         "amount": 1, "commission": 0.3, "entry_time": "2024-01-03T00:00:00", "exit_time": "2024-01-04T00:00:00"},
    ]
    metrics = engine._calculate_metrics(trades, 10000)
    assert metrics.total_trades == 2
    assert metrics.total_return > 0
    assert metrics.win_rate == 0.5
    assert metrics.profit_factor > 0
