import asyncio
import json
from typing import Any
from fastapi import WebSocket, WebSocketDisconnect
from loguru import logger


class WebSocketManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}
        self._running = False

    async def connect(self, websocket: WebSocket, channel: str = "global"):
        await websocket.accept()
        if channel not in self.active_connections:
            self.active_connections[channel] = []
        self.active_connections[channel].append(websocket)
        logger.info(f"WebSocket connected to channel '{channel}' ({len(self.active_connections[channel])} total)")

    def disconnect(self, websocket: WebSocket, channel: str = "global"):
        if channel in self.active_connections:
            self.active_connections[channel] = [
                ws for ws in self.active_connections[channel] if ws != websocket
            ]
            logger.info(f"WebSocket disconnected from channel '{channel}'")

    async def broadcast(self, channel: str, message: dict[str, Any]):
        if channel not in self.active_connections:
            return
        stale = []
        for websocket in self.active_connections[channel]:
            try:
                await websocket.send_json(message)
            except WebSocketDisconnect:
                stale.append(websocket)
            except Exception as e:
                logger.error(f"WebSocket send error: {e}")
                stale.append(websocket)
        for ws in stale:
            self.disconnect(ws, channel)

    async def broadcast_all(self, message: dict[str, Any]):
        for channel in list(self.active_connections.keys()):
            await self.broadcast(channel, message)


ws_manager = WebSocketManager()
