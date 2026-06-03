import asyncio
import ccxt.async_support as ccxt
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
from loguru import logger
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.candle import Candle


class HistoricalFetcher:
    def __init__(self):
        self.exchanges: dict[str, ccxt.Exchange] = {}

    async def _get_exchange(self, exchange_id: str) -> ccxt.Exchange:
        if exchange_id not in self.exchanges:
            exchange_class = getattr(ccxt, exchange_id)
            self.exchanges[exchange_id] = exchange_class({
                "apiKey": getattr(settings, f"{exchange_id}_api_key", None),
                "secret": getattr(settings, f"{exchange_id}_api_secret", None),
                "enableRateLimit": True,
                "options": {"defaultType": "future"},
            })
        return self.exchanges[exchange_id]

    async def fetch_ohlcv(
        self,
        exchange_id: str,
        pair: str,
        timeframe: str = "15m",
        since: Optional[datetime] = None,
        limit: int = 1000,
    ) -> list[dict]:
        exchange = await self._get_exchange(exchange_id)
        since_ts = int(since.timestamp() * 1000) if since else None
        try:
            raw = await exchange.fetch_ohlcv(pair, timeframe, since=since_ts, limit=limit)
            candles = []
            for item in raw:
                candles.append({
                    "pair": pair,
                    "timeframe": timeframe,
                    "ts": datetime.fromtimestamp(item[0] / 1000, tz=None),
                    "open": float(item[1]),
                    "high": float(item[2]),
                    "low": float(item[3]),
                    "close": float(item[4]),
                    "volume": float(item[5]),
                })
            return candles
        except Exception as e:
            logger.error(f"Error fetching OHLCV for {pair} on {exchange_id}: {e}")
            return []
        finally:
            await exchange.close()

    async def backfill(
        self,
        exchange_id: str,
        pair: str,
        timeframe: str,
        db: AsyncSession,
        days_back: int = 365 * 3,
    ) -> int:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days_back)

        result = await db.execute(
            select(Candle.ts).where(
                Candle.pair == pair,
                Candle.timeframe == timeframe,
            ).order_by(Candle.ts.desc()).limit(1)
        )
        last_row = result.scalar_one_or_none()
        if last_row:
            start_date = last_row.replace(tzinfo=None)

        logger.info(f"Backfilling {pair} ({timeframe}) from {start_date} to {end_date}")
        all_candles = []
        current_start = start_date
        while current_start < end_date:
            candles = await self.fetch_ohlcv(exchange_id, pair, timeframe, since=current_start)
            if not candles:
                break
            all_candles.extend(candles)
            current_start = candles[-1]["ts"]
            await asyncio.sleep(0.5)

        if all_candles:
            for c in all_candles:
                await db.merge(Candle(**c))
            await db.commit()

        logger.info(f"Backfilled {len(all_candles)} candles for {pair}")
        return len(all_candles)


class LiveFetcher:
    def __init__(self):
        self.connections: dict[str, ccxt.Exchange] = {}
        self._running = False

    async def connect_websocket(self, exchange_id: str):
        logger.info(f"Connecting WebSocket to {exchange_id}")
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({
            "apiKey": getattr(settings, f"{exchange_id}_api_key", None),
            "secret": getattr(settings, f"{exchange_id}_api_secret", None),
            "enableRateLimit": True,
            "options": {"defaultType": "future"},
        })
        self.connections[exchange_id] = exchange
        return exchange

    async def watch_ohlcv(self, exchange_id: str, pair: str, timeframe: str = "15m"):
        exchange = self.connections.get(exchange_id)
        if not exchange:
            exchange = await self.connect_websocket(exchange_id)
        self._running = True
        while self._running:
            try:
                raw = await exchange.watch_ohlcv(pair, timeframe)
                for item in raw:
                    candle = {
                        "pair": pair,
                        "timeframe": timeframe,
                        "ts": datetime.fromtimestamp(item[0] / 1000, tz=None),
                        "open": float(item[1]),
                        "high": float(item[2]),
                        "low": float(item[3]),
                        "close": float(item[4]),
                        "volume": float(item[5]),
                    }
                    yield candle
            except Exception as e:
                logger.error(f"WebSocket error for {pair}: {e}")
                await asyncio.sleep(5)

    def stop(self):
        self._running = False
