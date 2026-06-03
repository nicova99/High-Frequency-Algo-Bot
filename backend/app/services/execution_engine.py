import uuid
import ccxt.async_support as ccxt
from datetime import datetime
from typing import Optional
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings
from app.models.order import Order
from app.models.position import Position
from app.models.signal import Signal


class OrderManager:
    def __init__(self, exchange_id: str = "binance"):
        self.exchange_id = exchange_id
        self._exchange: Optional[ccxt.Exchange] = None

    async def _get_exchange(self) -> ccxt.Exchange:
        if self._exchange is None:
            exchange_class = getattr(ccxt, self.exchange_id)
            self._exchange = exchange_class({
                "apiKey": getattr(settings, f"{self.exchange_id}_api_key", None),
                "secret": getattr(settings, f"{self.exchange_id}_api_secret", None),
                "enableRateLimit": True,
                "options": {"defaultType": "future"},
            })
        return self._exchange

    async def create_order(
        self,
        pair: str,
        side: str,
        order_type: str,
        amount: float,
        price: Optional[float] = None,
        db: Optional[AsyncSession] = None,
        signal_id: Optional[uuid.UUID] = None,
    ) -> Order:
        exchange = await self._get_exchange()
        try:
            params = {}
            if order_type == "limit" and price:
                params["price"] = price

            raw_order = await exchange.create_order(pair, order_type, side, amount, price, params)

            order = Order(
                pair=pair,
                exchange_order_id=str(raw_order.get("id", "")),
                side=side,
                type=order_type,
                status=raw_order.get("status", "open"),
                amount=amount,
                price=price,
                filled_amount=float(raw_order.get("filled", 0)),
                avg_fill_price=float(raw_order.get("average", 0)) if raw_order.get("average") else None,
                commission=float(raw_order.get("fee", {}).get("cost", 0)) if raw_order.get("fee") else None,
                commission_asset=raw_order.get("fee", {}).get("currency") if raw_order.get("fee") else None,
                signal_id=signal_id,
            )

            if db:
                db.add(order)
                await db.commit()
                await db.refresh(order)

            logger.info(f"Order created: {side} {amount} {pair} @ {price or 'market'}")
            return order

        except Exception as e:
            logger.error(f"Failed to create order: {e}")
            raise

    async def cancel_order(self, order_id: uuid.UUID, db: AsyncSession):
        result = await db.execute(select(Order).where(Order.id == order_id))
        order = result.scalar_one_or_none()
        if not order:
            raise ValueError(f"Order {order_id} not found")

        exchange = await self._get_exchange()
        try:
            await exchange.cancel_order(order.exchange_order_id, order.pair)
            order.status = "cancelled"
            await db.commit()
            logger.info(f"Order {order_id} cancelled")
        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            raise

    async def get_order_status(self, order_id: uuid.UUID, db: AsyncSession) -> Optional[Order]:
        result = await db.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()


class PositionTracker:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_open_positions(self) -> list[Position]:
        result = await self.db.execute(
            select(Position).where(Position.status == "open")
        )
        return list(result.scalars().all())

    async def get_position(self, position_id: uuid.UUID) -> Optional[Position]:
        result = await self.db.execute(
            select(Position).where(Position.id == position_id)
        )
        return result.scalar_one_or_none()

    async def close_position(
        self,
        position_id: uuid.UUID,
        exit_price: float,
        close_order_id: Optional[uuid.UUID] = None,
    ) -> Position:
        result = await self.db.execute(
            select(Position).where(Position.id == position_id)
        )
        position = result.scalar_one_or_none()
        if not position:
            raise ValueError(f"Position {position_id} not found")

        position.status = "closed"
        position.exit_price = exit_price
        position.closed_at = datetime.utcnow()
        if close_order_id:
            position.close_order_id = close_order_id

        if position.entry_price and exit_price:
            if position.side == "long":
                position.pnl_realized = (exit_price - position.entry_price) * float(position.amount)
            else:
                position.pnl_realized = (position.entry_price - exit_price) * float(position.amount)

        await self.db.commit()
        await self.db.refresh(position)
        logger.info(f"Position {position_id} closed @ {exit_price} | PnL: {position.pnl_realized}")
        return position

    async def check_stop_losses(self, current_prices: dict[str, float]) -> list[Position]:
        triggered = []
        positions = await self.get_open_positions()
        for pos in positions:
            price = current_prices.get(pos.pair)
            if price and pos.stop_loss:
                if pos.side == "long" and price <= float(pos.stop_loss):
                    triggered.append(pos)
                elif pos.side != "long" and price >= float(pos.stop_loss):
                    triggered.append(pos)
        return triggered
