from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.position import Position
from app.models.order import Order
from app.schemas.trading import PositionResponse, OrderResponse, TradingModeRequest, TradingModeResponse

router = APIRouter(prefix="/api", tags=["trading"])
paper_mode = True


@router.get("/positions")
async def get_positions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Position).order_by(Position.opened_at.desc())
    )
    positions = result.scalars().all()
    return [
        PositionResponse(
            id=str(p.id), pair=p.pair, side=p.side,
            entry_price=float(p.entry_price), exit_price=float(p.exit_price) if p.exit_price else None,
            amount=float(p.amount), stop_loss=float(p.stop_loss) if p.stop_loss else None,
            take_profit=float(p.take_profit) if p.take_profit else None,
            pnl_realized=float(p.pnl_realized) if p.pnl_realized else None,
            pnl_unrealized=float(p.pnl_unrealized) if p.pnl_unrealized else None,
            status=p.status, is_paper=p.is_paper,
            opened_at=p.opened_at, closed_at=p.closed_at,
        )
        for p in positions
    ]


@router.get("/orders")
async def get_orders(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Order).order_by(Order.created_at.desc()).limit(100)
    )
    orders = result.scalars().all()
    return [
        OrderResponse(
            id=str(o.id), pair=o.pair, side=o.side,
            type=o.type, status=o.status,
            amount=float(o.amount), price=float(o.price) if o.price else None,
            avg_fill_price=float(o.avg_fill_price) if o.avg_fill_price else None,
            filled_amount=float(o.filled_amount) if o.filled_amount else None,
            commission=float(o.commission) if o.commission else None,
            is_paper=o.is_paper, created_at=o.created_at,
        )
        for o in orders
    ]


@router.post("/trading/mode")
async def set_trading_mode(req: TradingModeRequest):
    global paper_mode
    paper_mode = req.mode == "paper"
    return TradingModeResponse(mode=req.mode)


@router.get("/trading/mode")
async def get_trading_mode():
    return TradingModeResponse(mode="paper" if paper_mode else "live")
