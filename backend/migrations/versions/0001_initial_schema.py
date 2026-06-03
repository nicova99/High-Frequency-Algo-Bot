"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-06-03

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pairs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("symbol", sa.String(30), unique=True, nullable=False),
        sa.Column("exchange", sa.String(20), nullable=False),
        sa.Column("active", sa.Boolean(), default=True),
        sa.Column("added_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "candles",
        sa.Column("pair", sa.String(30), nullable=False),
        sa.Column("timeframe", sa.String(5), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open", sa.Numeric(20, 8)),
        sa.Column("high", sa.Numeric(20, 8)),
        sa.Column("low", sa.Numeric(20, 8)),
        sa.Column("close", sa.Numeric(20, 8)),
        sa.Column("volume", sa.Numeric(20, 8)),
        sa.PrimaryKeyConstraint("pair", "timeframe", "ts"),
    )
    op.execute("SELECT create_hypertable('candles', 'ts')")

    op.create_table(
        "signals",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("pair", sa.String(30)),
        sa.Column("timeframe", sa.String(5)),
        sa.Column("signal_type", sa.String(10)),
        sa.Column("price", sa.Numeric(20, 8)),
        sa.Column("rsi_value", sa.Numeric(10, 4)),
        sa.Column("ma_value", sa.Numeric(20, 8)),
        sa.Column("confidence", sa.Numeric(5, 4)),
        sa.Column("acted_upon", sa.Boolean(), default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "orders",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("pair", sa.String(30)),
        sa.Column("exchange_order_id", sa.String(100)),
        sa.Column("side", sa.String(4)),
        sa.Column("type", sa.String(10)),
        sa.Column("status", sa.String(20)),
        sa.Column("amount", sa.Numeric(20, 8)),
        sa.Column("price", sa.Numeric(20, 8)),
        sa.Column("avg_fill_price", sa.Numeric(20, 8)),
        sa.Column("filled_amount", sa.Numeric(20, 8)),
        sa.Column("commission", sa.Numeric(20, 8)),
        sa.Column("commission_asset", sa.String(10)),
        sa.Column("signal_id", UUID(as_uuid=True), sa.ForeignKey("signals.id")),
        sa.Column("is_paper", sa.Boolean(), default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "positions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("pair", sa.String(30)),
        sa.Column("side", sa.String(5)),
        sa.Column("entry_price", sa.Numeric(20, 8)),
        sa.Column("exit_price", sa.Numeric(20, 8)),
        sa.Column("amount", sa.Numeric(20, 8)),
        sa.Column("stop_loss", sa.Numeric(20, 8)),
        sa.Column("take_profit", sa.Numeric(20, 8)),
        sa.Column("pnl_realized", sa.Numeric(20, 8)),
        sa.Column("pnl_unrealized", sa.Numeric(20, 8)),
        sa.Column("commission_paid", sa.Numeric(20, 8)),
        sa.Column("funding_paid", sa.Numeric(20, 8)),
        sa.Column("status", sa.String(10)),
        sa.Column("open_order_id", UUID(as_uuid=True), sa.ForeignKey("orders.id")),
        sa.Column("close_order_id", UUID(as_uuid=True), sa.ForeignKey("orders.id")),
        sa.Column("is_paper", sa.Boolean(), default=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "portfolio_snapshots",
        sa.Column("ts", sa.DateTime(timezone=True), primary_key=True, server_default=sa.func.now()),
        sa.Column("equity", sa.Numeric(20, 8)),
        sa.Column("cash", sa.Numeric(20, 8)),
        sa.Column("open_positions_value", sa.Numeric(20, 8)),
        sa.Column("unrealized_pnl", sa.Numeric(20, 8)),
        sa.Column("daily_pnl", sa.Numeric(20, 8)),
        sa.Column("drawdown_pct", sa.Numeric(10, 4)),
    )
    op.execute("SELECT create_hypertable('portfolio_snapshots', 'ts')")

    op.create_table(
        "backtest_results",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.String(100)),
        sa.Column("config", JSONB),
        sa.Column("metrics", JSONB),
        sa.Column("equity_curve", JSONB),
        sa.Column("trades", JSONB),
        sa.Column("wfa_windows", JSONB),
        sa.Column("montecarlo", JSONB),
        sa.Column("status", sa.String(20)),
        sa.Column("progress", sa.Integer(), default=0),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "system_config",
        sa.Column("key", sa.String(100), primary_key=True),
        sa.Column("value", JSONB),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "system_logs",
        sa.Column("id", UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()")),
        sa.Column("ts", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("level", sa.String(10)),
        sa.Column("module", sa.String(50)),
        sa.Column("message", sa.Text()),
        sa.Column("context", JSONB),
    )
    op.execute("SELECT create_hypertable('system_logs', 'ts')")


def downgrade() -> None:
    op.drop_table("system_logs")
    op.drop_table("system_config")
    op.drop_table("backtest_results")
    op.drop_table("portfolio_snapshots")
    op.drop_table("positions")
    op.drop_table("orders")
    op.drop_table("signals")
    op.drop_table("candles")
    op.drop_table("pairs")
