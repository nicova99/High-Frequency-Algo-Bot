import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import settings
from app.core.websocket import ws_manager
from app.routers import data, strategy, risk, trading, backtest, analytics_router, config_router


def setup_logging():
    logger.remove()
    logger.add(
        sys.stdout,
        level=settings.log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    )
    logger.add(
        "logs/algobot_{time:YYYY-MM-DD}.log",
        rotation="1 day",
        retention="30 days",
        level=settings.log_level,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info(f"AlgoBot starting in {settings.environment} mode (paper={settings.paper_mode})")
    yield
    logger.info("AlgoBot shutting down")


app = FastAPI(
    title="AlgoBot API",
    description="Mean Reversion Multi-Pair Crypto Trading Bot",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(data.router)
app.include_router(strategy.router)
app.include_router(risk.router)
app.include_router(trading.router)
app.include_router(backtest.router)
app.include_router(analytics_router.router)
app.include_router(config_router.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0", "environment": settings.environment}


@app.get("/api/logs")
async def get_logs(limit: int = 100):
    import os
    log_file = "logs/algobot_{:Y-%m-%d}.log"
    try:
        with open(log_file, "r") as f:
            lines = f.readlines()
        return {"logs": lines[-limit:]}
    except (FileNotFoundError, OSError):
        return {"logs": []}
