from fastapi import APIRouter

from app.services.analytics import AnalyticsService
from app.schemas.analytics import AnalyticsSummaryResponse

router = APIRouter(prefix="/api/analytics", tags=["analytics"])
service = AnalyticsService()


@router.get("/summary")
async def analytics_summary():
    metrics = service.compute_metrics([])
    return AnalyticsSummaryResponse(**metrics.__dict__)


@router.get("/equity-curve")
async def equity_curve():
    return {"points": []}


@router.get("/monthly-returns")
async def monthly_returns():
    return service.monthly_returns([])


@router.get("/pair/{pair}")
async def pair_performance(pair: str):
    return {"pair": pair, "metrics": {}}
