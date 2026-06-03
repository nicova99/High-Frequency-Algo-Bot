from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database import get_db
from app.models.candle import Candle
from app.models.pair import Pair
from app.schemas.data import CandleResponse, DataStatus, RefreshRequest
from app.services.data_fetcher import HistoricalFetcher

router = APIRouter(prefix="/api/data", tags=["data"])
fetcher = HistoricalFetcher()


@router.get("/pairs")
async def list_pairs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Pair).where(Pair.active == True))
    pairs = result.scalars().all()
    return [{"symbol": p.symbol, "exchange": p.exchange, "active": p.active} for p in pairs]


@router.get("/ohlcv/{pair}")
async def get_ohlcv(
    pair: str,
    timeframe: str = "15m",
    limit: int = 1000,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Candle).where(
            Candle.pair == pair,
            Candle.timeframe == timeframe,
        ).order_by(Candle.ts.desc()).limit(limit)
    )
    candles = result.scalars().all()
    return [
        CandleResponse(
            pair=c.pair, timeframe=c.timeframe, ts=c.ts,
            open=float(c.open), high=float(c.high), low=float(c.low),
            close=float(c.close), volume=float(c.volume),
        )
        for c in reversed(candles)
    ]


@router.get("/status")
async def data_status():
    return DataStatus(exchange="binance", connected=True, active_pairs=0)


@router.post("/refresh/{pair}")
async def refresh_data(pair: str, req: RefreshRequest, db: AsyncSession = Depends(get_db)):
    count = await fetcher.backfill("binance", pair, "15m", db, days_back=req.days_back)
    return {"pair": pair, "candles_fetched": count}
