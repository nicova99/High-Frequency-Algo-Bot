import pandas as pd
import numpy as np
from typing import Optional
from dataclasses import dataclass, field, asdict


def compute_sma(series: pd.Series, length: int) -> pd.Series:
    return series.rolling(window=length).mean()


def compute_rsi(series: pd.Series, length: int) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=length).mean()
    avg_loss = loss.rolling(window=length).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi


def compute_atr(high: pd.Series, low: pd.Series, close: pd.Series, length: int) -> pd.Series:
    prev_close = close.shift(1)
    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=length).mean()
    return atr
from loguru import logger


@dataclass
class StrategyConfig:
    name: str = "MeanReversion_MA50_RSI2"
    timeframe: str = "15m"
    ma_period: int = 50
    rsi_period: int = 2
    rsi_entry: int = 30
    rsi_exit: int = 65
    require_above_ma: bool = True
    min_volume_usdt: float = 1_000_000
    blacklist: list[str] = field(default_factory=list)
    entry_type: str = "market"
    exit_type: str = "market"


@dataclass
class Signal:
    pair: str
    signal_type: str
    price: float
    rsi_value: float
    ma_value: float
    confidence: float


class StrategyEngine:
    def __init__(self, config: Optional[StrategyConfig] = None):
        self.config = config or StrategyConfig()

    def update_config(self, config: StrategyConfig):
        self.config = config
        logger.info(f"Strategy config updated: {config.name}")

    def compute_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["ma"] = compute_sma(df["close"], length=self.config.ma_period)
        df["rsi"] = compute_rsi(df["close"], length=self.config.rsi_period)
        df["atr"] = compute_atr(df["high"], df["low"], df["close"], length=14)
        return df

    def generate_signals(self, df: pd.DataFrame, pair: str) -> list[Signal]:
        df = self.compute_indicators(df)
        signals: list[Signal] = []

        if df.empty or "ma" not in df.columns or "rsi" not in df.columns:
            return signals

        last = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else last

        price = float(last["close"])
        ma_val = float(last["ma"]) if pd.notna(last["ma"]) else None
        rsi_val = float(last["rsi"]) if pd.notna(last["rsi"]) else None

        if ma_val is None or rsi_val is None:
            return signals

        volume_ok = True
        if self.config.min_volume_usdt > 0:
            vol_col = "volume"
            if vol_col in df.columns:
                volume_ok = float(last[vol_col]) >= self.config.min_volume_usdt

        if pair in self.config.blacklist:
            return signals

        if volume_ok:
            if self.config.require_above_ma and price > ma_val:
                if rsi_val < self.config.rsi_entry:
                    confidence = max(0, (self.config.rsi_entry - rsi_val) / self.config.rsi_entry)
                    signals.append(Signal(
                        pair=pair,
                        signal_type="long_entry",
                        price=price,
                        rsi_value=rsi_val,
                        ma_value=ma_val,
                        confidence=round(min(confidence, 1.0), 4),
                    ))
                    logger.info(f"LONG signal {pair} @ {price} | RSI: {rsi_val:.2f} | MA: {ma_val:.2f}")

            if rsi_val > self.config.rsi_exit:
                signals.append(Signal(
                    pair=pair,
                    signal_type="long_exit",
                    price=price,
                    rsi_value=rsi_val,
                    ma_value=ma_val,
                    confidence=1.0,
                ))
                logger.info(f"EXIT signal {pair} @ {price} | RSI: {rsi_val:.2f}")

        return signals

    def get_config_dict(self) -> dict:
        return asdict(self.config)
