from typing import Optional
from loguru import logger
from app.config import settings


class NotificationService:
    def __init__(self):
        self.telegram_enabled = bool(settings.telegram_bot_token and settings.telegram_chat_id)

    async def send_telegram(self, message: str) -> bool:
        if not self.telegram_enabled:
            logger.debug(f"Telegram not configured. Would send: {message}")
            return False
        try:
            import httpx
            url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
            payload = {
                "chat_id": settings.telegram_chat_id,
                "text": message,
                "parse_mode": "HTML",
            }
            async with httpx.AsyncClient() as client:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
            logger.info(f"Telegram notification sent: {message[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Failed to send Telegram notification: {e}")
            return False

    async def notify_signal(self, pair: str, signal_type: str, price: float, rsi: float):
        emoji = "🔔"
        text = f"{emoji} Señal {signal_type.upper()} {pair} @ ${price:,.2f} | RSI: {rsi:.1f}"
        await self.send_telegram(text)

    async def notify_order_executed(self, side: str, pair: str, amount: float, price: float, stop_loss: float):
        emoji = "✅" if side == "buy" else "🎯"
        text = f"{emoji} {side.capitalize()} {amount:.4f} {pair} @ ${price:,.2f}"
        if stop_loss:
            text += f" | SL: ${stop_loss:,.2f}"
        await self.send_telegram(text)

    async def notify_stop_loss(self, pair: str, pnl: float, pnl_pct: float):
        text = f"🛑 Stop loss {pair} | PnL: ${pnl:,.2f} ({pnl_pct:+.2f}%)"
        await self.send_telegram(text)

    async def notify_circuit_breaker(self, reason: str):
        text = f"🚨 CIRCUIT BREAKER: {reason}"
        await self.send_telegram(text)

    async def notify_error(self, exchange: str, error: str):
        text = f"❌ Error de conexión con {exchange}: {error}"
        await self.send_telegram(text)

    async def notify_reconnect(self, exchange: str):
        text = f"🔄 Reconectado a {exchange}"
        await self.send_telegram(text)


notification_service = NotificationService()
