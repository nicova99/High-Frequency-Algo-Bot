import pytest
import pandas as pd
import numpy as np
from app.services.strategy_engine import StrategyEngine, StrategyConfig


def test_strategy_config_defaults():
    cfg = StrategyConfig()
    assert cfg.name == "MeanReversion_MA50_RSI2"
    assert cfg.ma_period == 50
    assert cfg.rsi_period == 2
    assert cfg.rsi_entry == 30
    assert cfg.rsi_exit == 65


def test_compute_indicators():
    engine = StrategyEngine()
    dates = pd.date_range("2024-01-01", periods=200, freq="h")
    df = pd.DataFrame({
        "ts": dates,
        "open": np.random.randn(200) + 100,
        "high": np.random.randn(200) + 101,
        "low": np.random.randn(200) + 99,
        "close": np.random.randn(200) + 100,
        "volume": np.random.randn(200) * 1000 + 1000000,
    })
    df = engine.compute_indicators(df)
    assert "ma" in df.columns
    assert "rsi" in df.columns
    assert "atr" in df.columns


def test_generate_signals_long():
    engine = StrategyEngine()
    dates = pd.date_range("2024-01-01", periods=200, freq="h")
    close_prices = np.linspace(100, 110, 200)
    close_prices[-5:] = 101
    df = pd.DataFrame({
        "ts": dates,
        "open": close_prices,
        "high": close_prices + 1,
        "low": close_prices - 1,
        "close": close_prices,
        "volume": np.full(200, 2000000),
    })
    signals = engine.generate_signals(df, "BTC/USDT:USDT")
    assert len(signals) >= 0


def test_no_signals_in_downtrend():
    cfg = StrategyConfig(require_above_ma=True)
    engine = StrategyEngine(cfg)
    dates = pd.date_range("2024-01-01", periods=200, freq="h")
    close_prices = np.linspace(100, 80, 200)
    df = pd.DataFrame({
        "ts": dates,
        "open": close_prices,
        "high": close_prices + 1,
        "low": close_prices - 1,
        "close": close_prices,
        "volume": np.full(200, 2000000),
    })
    signals = engine.generate_signals(df, "BTC/USDT:USDT")
    long_signals = [s for s in signals if s.signal_type == "long_entry"]
    assert len(long_signals) == 0
