import uuid
from datetime import datetime
from sqlalchemy import String, Numeric, Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class Position(Base):
    __tablename__ = "positions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pair: Mapped[str] = mapped_column(String(30))
    side: Mapped[str] = mapped_column(String(5))
    entry_price: Mapped[float] = mapped_column(Numeric(20, 8))
    exit_price: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    amount: Mapped[float] = mapped_column(Numeric(20, 8))
    stop_loss: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    take_profit: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    pnl_realized: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    pnl_unrealized: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    commission_paid: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    funding_paid: Mapped[float] = mapped_column(Numeric(20, 8), nullable=True)
    status: Mapped[str] = mapped_column(String(10))
    open_order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    close_order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    is_paper: Mapped[bool] = mapped_column(Boolean, default=False)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    closed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
