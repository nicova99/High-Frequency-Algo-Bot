from datetime import datetime
from sqlalchemy import Numeric, DateTime, PrimaryKeyConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class PortfolioSnapshot(Base):
    __tablename__ = "portfolio_snapshots"

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True, server_default=func.now())
    equity: Mapped[float] = mapped_column(Numeric(20, 8))
    cash: Mapped[float] = mapped_column(Numeric(20, 8))
    open_positions_value: Mapped[float] = mapped_column(Numeric(20, 8))
    unrealized_pnl: Mapped[float] = mapped_column(Numeric(20, 8))
    daily_pnl: Mapped[float] = mapped_column(Numeric(20, 8))
    drawdown_pct: Mapped[float] = mapped_column(Numeric(10, 4))
