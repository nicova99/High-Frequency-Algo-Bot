from fastapi import APIRouter

from app.schemas.risk import RiskConfigRequest, RiskStatusResponse, CircuitBreakerAction
from app.services.risk_manager import RiskManager, RiskConfig

router = APIRouter(prefix="/api/risk", tags=["risk"])
rm = RiskManager()


@router.get("/status")
async def risk_status():
    return RiskStatusResponse(
        circuit_breakers_active=rm.check_circuit_breakers(),
        open_positions=rm.open_positions_count,
        daily_pnl=rm.daily_pnl,
        current_drawdown_pct=0,
        can_trade=not rm.circuit_breakers.any_active,
    )


@router.get("/config")
async def get_risk_config():
    return rm.get_config_dict()


@router.put("/config")
async def update_risk_config(req: RiskConfigRequest):
    cfg = RiskConfig(**req.model_dump())
    rm.update_config(cfg)
    return {"status": "ok", "config": req}


@router.post("/circuit-breaker")
async def circuit_breaker_action(action: CircuitBreakerAction):
    if action.action == "reset":
        rm.circuit_breakers.reset_all()
    return {"status": "ok", "action": action.action}
