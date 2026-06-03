import uuid
from datetime import datetime
from typing import Optional
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order
from app.models.position import Position


class PaperTradingEngine:
    def __init__(self, initial_capital: float = 10000.0):
        self.capital = initial_capital
        self.paper_balance = initial_capital

    async def execute_buy(
        self,
        pair: str,
        amount: float,
        price: float,
        signal_id: Optional[uuid.UUID] = None,
        db: Optional[AsyncSession] = None,
        commission_pct: float = 0.0004,
        slippage_pct: float = 0.001,
    ) -> tuple[Order, Position]:
        slippage = price * slippage_pct
        fill_price = price + slippage
        commission = amount * fill_price * commission_pct
        total_cost = amount * fill_price + commission

        if total_cost > self.paper_balance:
            raise ValueError(f"Insufficient paper balance: {self.paper_balance} < {total_cost}")

        self.paper_balance -= total_cost

        order = Order(
            pair=pair,
            side="buy",
            type="market",
            status="filled",
            amount=amount,
            price=fill_price,
            avg_fill_price=fill_price,
            filled_amount=amount,
            commission=commission,
            is_paper=True,
            signal_id=signal_id,
        )

        position = Position(
            pair=pair,
            side="long",
            entry_price=fill_price,
            amount=amount,
            stop_loss=fill_price * 0.98,
            status="open",
            is_paper=True,
        )

        if db:
            db.add(order)
            await db.flush()
            position.open_order_id = order.id
            db.add(position)
            await db.commit()
            await db.refresh(order)
            await db.refresh(position)

        logger.info(f"[PAPER] Bought {amount} {pair} @ {fill_price}")
        return order, position

    async def execute_sell(
        self,
        position: Position,
        price: float,
        db: Optional[AsyncSession] = None,
        commission_pct: float = 0.0004,
        slippage_pct: float = 0.001,
    ) -> Order:
        slippage = price * slippage_pct
        fill_price = price - slippage
        amount = float(position.amount)
        commission = amount * fill_price * commission_pct

        pnl = (fill_price - float(position.entry_price)) * amount
        self.paper_balance += amount * fill_price - commission

        order = Order(
            pair=position.pair,
            side="sell",
            type="market",
            status="filled",
            amount=amount,
            price=fill_price,
            avg_fill_price=fill_price,
            filled_amount=amount,
            commission=commission,
            is_paper=True,
        )

        position.status = "closed"
        position.exit_price = fill_price
        position.pnl_realized = pnl
        position.closed_at = datetime.utcnow()

        if db:
            db.add(order)
            await db.flush()
            position.close_order_id = order.id
            await db.commit()
            await db.refresh(order)

        logger.info(f"[PAPER] Sold {amount} {position.pair} @ {fill_price} | PnL: {pnl:.2f}")
        return order

    def get_balance(self) -> float:
        return self.paper_balance
