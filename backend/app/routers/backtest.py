import uuid
from fastapi import APIRouter
from loguru import logger

from app.schemas.backtest import (
    BacktestConfigRequest,
    BacktestJobResponse,
    BacktestResultResponse,
)
from app.services.backtest_engine import BacktestEngine, BacktestConfig

router = APIRouter(prefix="/api/backtest", tags=["backtest"])
active_jobs: dict[str, BacktestEngine] = {}


@router.post("/run")
async def run_backtest(config: BacktestConfigRequest):
    job_id = str(uuid.uuid4())
    engine = BacktestEngine()
    active_jobs[job_id] = engine

    bt_config = BacktestConfig(**config.model_dump())
    result = await engine.run_backtest(bt_config, {})

    return BacktestResultResponse(
        job_id=job_id,
        status=result.get("status", "failed"),
        metrics=result.get("metrics"),
        trades=result.get("trades"),
        equity_curve=result.get("equity_curve"),
        error=result.get("error"),
    )


@router.get("/status/{job_id}")
async def backtest_status(job_id: str):
    engine = active_jobs.get(job_id)
    progress = engine.progress if engine else 0
    return BacktestJobResponse(job_id=job_id, status="running" if engine else "completed", progress=progress)


@router.post("/wfa")
async def run_wfa(config: BacktestConfigRequest):
    job_id = str(uuid.uuid4())
    engine = BacktestEngine()
    active_jobs[job_id] = engine

    bt_config = BacktestConfig(**config.model_dump())
    result = await engine.run_wfa(bt_config, {})

    return {"job_id": job_id, "status": "completed", "wfa_windows": result}


@router.post("/montecarlo")
async def run_monte_carlo(trades: list[dict], iterations: int = 1000):
    engine = BacktestEngine()
    result = await engine.run_monte_carlo(trades, iterations)
    return result


@router.post("/optimize")
async def run_optimization(config: BacktestConfigRequest):
    job_id = str(uuid.uuid4())
    engine = BacktestEngine()
    active_jobs[job_id] = engine

    bt_config = BacktestConfig(**config.model_dump())
    result = await engine.run_optimization(bt_config, {})

    return {"job_id": job_id, "status": "completed", "optimization": result}
