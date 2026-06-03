import uuid
from datetime import datetime
from sqlalchemy import String, Numeric, Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class Signal(Base):
    __tablename__ = "signals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pair: Mapped[str] = mapped_column(String(30))
    timeframe: Mapped[str] = mapped_column(String(5))
    signal_type: Mapped[str] = mapped_column(String(10))
    price: Mapped[float] = mapped_column(Numeric(20, 8))
    rsi_value: Mapped[float] = mapped_column(Numeric(10, 4))
    ma_value: Mapped[float] = mapped_column(Numeric(20, 8))
    confidence: Mapped[float] = mapped_column(Numeric(5, 4))
    acted_upon: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
