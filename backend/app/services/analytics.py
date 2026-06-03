import numpy as np
import pandas as pd
from typing import Optional
from loguru import logger
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta


@dataclass
class AnalyticsMetrics:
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
    avg_trade_duration_hours: float = 0.0


class AnalyticsService:
    @staticmethod
    def compute_metrics(
        trades: list[dict],
        equity_curve: Optional[list[dict]] = None,
        initial_capital: float = 10000.0,
    ) -> AnalyticsMetrics:
        metrics = AnalyticsMetrics()
        if not trades:
            return metrics

        metrics.total_trades = len(trades)
        pnls = [t.get("pnl", 0) for t in trades]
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

        returns = np.array(pnls) / initial_capital if initial_capital > 0 else np.array(pnls)
        if len(returns) > 1 and np.std(returns) > 0:
            metrics.sharpe_ratio = float(np.mean(returns) / np.std(returns) * np.sqrt(252))
            downside = returns[returns < 0]
            if len(downside) > 0 and np.std(downside) > 0:
                metrics.sortino_ratio = float(np.mean(returns) / np.std(downside) * np.sqrt(252))

        if equity_curve:
            equity_values = [e.get("equity", initial_capital) for e in equity_curve]
            cumulative = np.array(equity_values)
        else:
            cumulative = np.cumsum(pnls) + initial_capital

        peak = np.maximum.accumulate(cumulative)
        drawdown = (peak - cumulative) / peak * 100
        metrics.max_drawdown = float(np.max(drawdown)) if len(drawdown) > 0 else 0

        durations = []
        for t in trades:
            entry = t.get("entry_time")
            exit_t = t.get("exit_time")
            if entry and exit_t:
                try:
                    entry_dt = datetime.fromisoformat(entry)
                    exit_dt = datetime.fromisoformat(exit_t)
                    durations.append((exit_dt - entry_dt).total_seconds() / 3600)
                except (ValueError, TypeError):
                    pass
        metrics.avg_trade_duration_hours = float(np.mean(durations)) if durations else 0

        num_trading_days = max(len(trades), 1)
        if num_trading_days > 0 and initial_capital > 0:
            metrics.cagr = ((final_equity / initial_capital) ** (365 / num_trading_days) - 1) * 100
            if metrics.max_drawdown > 0:
                metrics.calmar_ratio = metrics.cagr / metrics.max_drawdown
                metrics.recovery_factor = metrics.total_return / metrics.max_drawdown

        return metrics

    @staticmethod
    def monthly_returns(trades: list[dict]) -> dict:
        monthly = {}
        for t in trades:
            exit_t = t.get("exit_time")
            if not exit_t:
                continue
            try:
                dt = datetime.fromisoformat(exit_t)
                key = dt.strftime("%Y-%m")
                if key not in monthly:
                    monthly[key] = 0
                monthly[key] += t.get("pnl", 0)
            except (ValueError, TypeError):
                pass
        return monthly

    @staticmethod
    def pair_performance(trades: list[dict]) -> dict:
        pairs = {}
        for t in trades:
            pair = t.get("pair", "unknown")
            if pair not in pairs:
                pairs[pair] = {"trades": 0, "pnl": 0.0, "wins": 0, "losses": 0}
            pairs[pair]["trades"] += 1
            pnl = t.get("pnl", 0)
            pairs[pair]["pnl"] += pnl
            if pnl > 0:
                pairs[pair]["wins"] += 1
            else:
                pairs[pair]["losses"] += 1
        return pairs

    @staticmethod
    def hourly_distribution(trades: list[dict]) -> dict:
        hours = {str(h): 0 for h in range(24)}
        for t in trades:
            exit_t = t.get("exit_time")
            if not exit_t:
                continue
            try:
                dt = datetime.fromisoformat(exit_t)
                hour = str(dt.hour)
                hours[hour] = hours.get(hour, 0) + 1
            except (ValueError, TypeError):
                pass
        return hours
