import asyncio
import uuid
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional
from loguru import logger
from dataclasses import dataclass, field

from app.services.strategy_engine import StrategyEngine, StrategyConfig


@dataclass
class BacktestConfig:
    pairs: list[str] = field(default_factory=lambda: ["BTC/USDT:USDT", "ETH/USDT:USDT"])
    timeframe: str = "15m"
    start_date: str = "2022-01-01"
    end_date: str = "2025-12-31"
    initial_capital: float = 10000.0
    commission: float = 0.0004
    slippage_pct: float = 0.001
    wfa_enabled: bool = False
    wfa_n_windows: int = 12
    wfa_is_ratio: float = 0.7
    wfa_oos_ratio: float = 0.3
    monte_carlo_enabled: bool = False
    monte_carlo_iterations: int = 1000
    optimization_enabled: bool = False
    param_grid: dict = field(default_factory=lambda: {
        "ma_period": [20, 50, 100],
        "rsi_period": [2, 5],
        "rsi_entry": [25, 30],
        "rsi_exit": [60, 65],
    })


@dataclass
class BacktestMetrics:
    total_return: float = 0.0
    cagr: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    max_drawdown: float = 0.0
    calmar_ratio: float = 0.0
    recovery_factor: float = 0.0
    win_rate: float = 0.0
    profit_factor: float = 0.0
    avg_win_loss: float = 0.0
    expectancy: float = 0.0
    total_trades: int = 0
    avg_trade_duration: float = 0.0


class BacktestEngine:
    def __init__(self):
        self._running = False
        self._progress = 0

    @property
    def progress(self) -> int:
        return self._progress

    async def run_backtest(
        self,
        config: BacktestConfig,
        ohlcv_data: dict[str, pd.DataFrame],
    ) -> dict:
        self._running = True
        self._progress = 0
        job_id = str(uuid.uuid4())

        try:
            strategy_config = StrategyConfig(
                timeframe=config.timeframe,
            )
            engine = StrategyEngine(config=strategy_config)

            all_trades = []
            equity_curve = [{"ts": config.start_date, "equity": config.initial_capital}]
            portfolio_value = config.initial_capital

            total_pairs = len(config.pairs)
            for idx, pair in enumerate(config.pairs):
                if not self._running:
                    break

                df = ohlcv_data.get(pair)
                if df is None or df.empty:
                    logger.warning(f"No data for {pair}, skipping")
                    continue

                df = df.sort_values("ts")
                df = engine.compute_indicators(df)

                signals = engine.generate_signals(df, pair)
                pair_equity = self._simulate_trades(
                    df, signals, pair, portfolio_value, config
                )
                all_trades.extend(pair_equity.get("trades", []))

                self._progress = int((idx + 1) / total_pairs * 100)
                await asyncio.sleep(0)

            metrics = self._calculate_metrics(all_trades, config.initial_capital)
            return {
                "job_id": job_id,
                "metrics": metrics.__dict__,
                "trades": all_trades,
                "equity_curve": equity_curve,
                "status": "completed",
            }

        except Exception as e:
            logger.error(f"Backtest failed: {e}")
            return {"job_id": job_id, "status": "failed", "error": str(e)}
        finally:
            self._running = False
            self._progress = 100

    def _simulate_trades(
        self,
        df: pd.DataFrame,
        signals: list,
        pair: str,
        initial_capital: float,
        config: BacktestConfig,
    ) -> dict:
        trades = []
        position = None
        for sig in signals:
            if sig.signal_type == "long_entry" and position is None:
                position = {
                    "pair": pair,
                    "entry_price": sig.price,
                    "entry_time": str(df.iloc[-1]["ts"]) if "ts" in df.columns else datetime.now().isoformat(),
                    "amount": config.initial_capital * 0.01 / sig.price,
                }
            elif sig.signal_type == "long_exit" and position is not None:
                exit_price = sig.price
                slippage = exit_price * config.slippage_pct
                fill_price = exit_price - slippage
                pnl = (fill_price - position["entry_price"]) * position["amount"]
                commission_entry = position["amount"] * position["entry_price"] * config.commission
                commission_exit = position["amount"] * fill_price * config.commission
                total_commission = commission_entry + commission_exit

                trades.append({
                    "pair": pair,
                    "entry_price": position["entry_price"],
                    "exit_price": fill_price,
                    "amount": position["amount"],
                    "pnl": pnl - total_commission,
                    "commission": total_commission,
                    "entry_time": position["entry_time"],
                    "exit_time": str(df.iloc[-1]["ts"]) if "ts" in df.columns else datetime.now().isoformat(),
                })
                position = None

        return {"trades": trades}

    def _calculate_metrics(self, trades: list, initial_capital: float) -> BacktestMetrics:
        metrics = BacktestMetrics()
        if not trades:
            return metrics

        metrics.total_trades = len(trades)
        pnls = [t["pnl"] for t in trades]
        total_pnl = sum(pnls)
        final_equity = initial_capital + total_pnl
        metrics.total_return = ((final_equity / initial_capital) - 1) * 100

        winners = [p for p in pnls if p > 0]
        losers = [p for p in pnls if p <= 0]
        metrics.win_rate = len(winners) / len(pnls) if pnls else 0

        gross_profit = sum(winners) if winners else 0
        gross_loss = abs(sum(losers)) if losers else 1
        metrics.profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0

        avg_win = np.mean(winners) if winners else 0
        avg_loss = abs(np.mean(losers)) if losers else 1
        metrics.avg_win_loss = avg_win / avg_loss if avg_loss > 0 else 0

        metrics.expectancy = metrics.win_rate * avg_win - (1 - metrics.win_rate) * avg_loss

        returns = np.array([t["pnl"] / initial_capital for t in trades])
        if len(returns) > 1:
            metrics.sharpe_ratio = (np.mean(returns) / np.std(returns) * np.sqrt(252)) if np.std(returns) > 0 else 0
            downside = returns[returns < 0]
            metrics.sortino_ratio = (np.mean(returns) / np.std(downside) * np.sqrt(252)) if len(downside) > 0 and np.std(downside) > 0 else 0

        cumulative = np.cumsum(pnls) + initial_capital
        peak = np.maximum.accumulate(cumulative)
        drawdown = (peak - cumulative) / peak * 100
        metrics.max_drawdown = np.max(drawdown) if len(drawdown) > 0 else 0

        days = len(trades)
        if days > 0 and metrics.max_drawdown > 0:
            metrics.cagr = ((final_equity / initial_capital) ** (365 / max(days, 1)) - 1) * 100
            metrics.calmar_ratio = metrics.cagr / metrics.max_drawdown if metrics.max_drawdown > 0 else 0
            metrics.recovery_factor = metrics.total_return / metrics.max_drawdown if metrics.max_drawdown > 0 else 0

        return metrics

    def stop(self):
        self._running = False

    async def run_wfa(self, config: BacktestConfig, ohlcv_data: dict[str, pd.DataFrame]) -> dict:
        logger.info(f"Running WFA with {config.wfa_n_windows} windows")
        window_results = []
        date_range = pd.date_range(start=config.start_date, end=config.end_date, freq="ME")
        n_windows = min(config.wfa_n_windows, len(date_range) - 1)

        for i in range(n_windows):
            if not self._running:
                break
            split_idx = int(len(date_range) * config.wfa_is_ratio)
            wfa_cfg = BacktestConfig(
                pairs=config.pairs,
                timeframe=config.timeframe,
                start_date=str(date_range[i].date()),
                end_date=str(date_range[min(i + split_idx, len(date_range) - 1)].date()),
                initial_capital=config.initial_capital,
                commission=config.commission,
            )
            result = await self.run_backtest(wfa_cfg, ohlcv_data)
            window_results.append(result)
            self._progress = int((i + 1) / n_windows * 100)

        return {
            "windows": window_results,
            "oos_metrics": self._aggregate_wfa(window_results),
        }

    def _aggregate_wfa(self, window_results: list[dict]) -> dict:
        all_trades = []
        for w in window_results:
            all_trades.extend(w.get("trades", []))
        metrics = self._calculate_metrics(all_trades, 10000)
        return metrics.__dict__

    async def run_monte_carlo(self, trades: list[dict], iterations: int = 1000) -> dict:
        logger.info(f"Running Monte Carlo with {iterations} iterations")
        results = []
        pnls = [t["pnl"] for t in trades]

        for _ in range(iterations):
            sampled = np.random.choice(pnls, size=len(pnls), replace=True)
            results.append(float(np.sum(sampled)))

        results = np.array(results)
        return {
            "mean": float(np.mean(results)),
            "std": float(np.std(results)),
            "percentile_5": float(np.percentile(results, 5)),
            "percentile_25": float(np.percentile(results, 25)),
            "percentile_50": float(np.percentile(results, 50)),
            "percentile_75": float(np.percentile(results, 75)),
            "percentile_95": float(np.percentile(results, 95)),
        }

    async def run_optimization(
        self,
        config: BacktestConfig,
        ohlcv_data: dict[str, pd.DataFrame],
    ) -> dict:
        logger.info("Running parameter optimization")
        results = []
        grid = config.param_grid
        import itertools

        keys = list(grid.keys())
        values = list(grid.values())
        total = len(list(itertools.product(*values)))

        for idx, combo in enumerate(itertools.product(*values)):
            if not self._running:
                break
            params = dict(zip(keys, combo))
            opt_cfg = BacktestConfig(
                pairs=config.pairs,
                timeframe=config.timeframe,
                start_date=config.start_date,
                end_date=config.end_date,
                initial_capital=config.initial_capital,
            )
            result = await self.run_backtest(opt_cfg, ohlcv_data)
            result["params"] = params
            results.append(result)
            self._progress = int((idx + 1) / total * 100)

        results.sort(key=lambda r: r.get("metrics", {}).get("sharpe_ratio", 0), reverse=True)
        return {"results": results, "best": results[0] if results else None}
