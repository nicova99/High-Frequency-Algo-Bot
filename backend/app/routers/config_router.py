from fastapi import APIRouter

from app.schemas.config import (
    ExchangeConfigRequest,
    NotificationConfigRequest,
    SystemConfigRequest,
    TestConnectionResponse,
)

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("/exchange")
async def get_exchange_config():
    return {"exchange": "binance", "testnet": True, "configured": False}


@router.put("/exchange")
async def update_exchange_config(req: ExchangeConfigRequest):
    return {"status": "ok", "exchange": "binance"}


@router.post("/exchange/test")
async def test_exchange_connection():
    return TestConnectionResponse(success=False, message="Not connected")


@router.get("/notifications")
async def get_notification_config():
    return {
        "telegram_configured": False,
        "notify_on_signal": True,
        "notify_on_order": True,
        "notify_on_stop": True,
        "notify_on_circuit_breaker": True,
        "notify_on_error": True,
    }


@router.put("/notifications")
async def update_notification_config(req: NotificationConfigRequest):
    return {"status": "ok"}


@router.get("/system")
async def get_system_config():
    return {"paper_mode": True, "timeframe": "15m", "signal_interval_minutes": 15}


@router.put("/system")
async def update_system_config(req: SystemConfigRequest):
    return {"status": "ok", "config": req}
