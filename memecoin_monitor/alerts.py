"""Canais de alerta: console (sempre ativo), Telegram e Discord (opcionais)."""

import logging

import requests

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 15


class AlertManager:
    def __init__(self, config):
        self.config = config

    def send(self, message: str) -> None:
        logger.warning("ALERTA: %s", message)
        if self.config.telegram_bot_token and self.config.telegram_chat_id:
            self._send_telegram(message)
        if self.config.discord_webhook_url:
            self._send_discord(message)

    def _send_telegram(self, message: str) -> None:
        url = f"https://api.telegram.org/bot{self.config.telegram_bot_token}/sendMessage"
        try:
            response = requests.post(
                url,
                json={"chat_id": self.config.telegram_chat_id, "text": message},
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Falha ao enviar alerta no Telegram: %s", exc)

    def _send_discord(self, message: str) -> None:
        try:
            response = requests.post(
                self.config.discord_webhook_url,
                json={"content": message},
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Falha ao enviar alerta no Discord: %s", exc)
