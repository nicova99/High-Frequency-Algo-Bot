from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.signal import Signal
from app.schemas.strategy import StrategyConfigRequest, StrategyConfigResponse, SignalResponse
from app.services.strategy_engine import StrategyEngine, StrategyConfig

router = APIRouter(prefix="/api/strategy", tags=["strategy"])
engine = StrategyEngine()


@router.get("/config")
async def get_config():
    config = engine.get_config_dict()
    return StrategyConfigResponse(config=StrategyConfigRequest(**config))


@router.put("/config")
async def update_config(req: StrategyConfigRequest):
    cfg = StrategyConfig(**req.model_dump())
    engine.update_config(cfg)
    return {"status": "ok", "config": req}


@router.get("/signals")
async def get_signals(limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Signal).order_by(Signal.created_at.desc()).limit(limit)
    )
    signals = result.scalars().all()
    return [
        SignalResponse(
            id=str(s.id), pair=s.pair, signal_type=s.signal_type,
            price=float(s.price), rsi_value=float(s.rsi_value),
            ma_value=float(s.ma_value), confidence=float(s.confidence),
            acted_upon=s.acted_upon, created_at=s.created_at,
        )
        for s in signals
    ]


@router.get("/pairs/active")
async def active_pairs():
    return {"pairs": []}
