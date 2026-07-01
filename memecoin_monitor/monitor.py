"""Loop principal do monitor: coleta preços, detecta variações e dispara alertas."""

import logging
import time

from .alerts import AlertManager
from .config import Config
from .sources import fetch_coingecko, fetch_dexscreener

logger = logging.getLogger(__name__)


class Monitor:
    def __init__(self, config: Config):
        self.config = config
        self.alerts = AlertManager(config)
        # Última leitura de preço por moeda, para detectar variação entre ciclos
        self.last_prices = {}
        # Momento do último alerta por (moeda, tipo), para respeitar o cooldown
        self.last_alert_at = {}

    def run_forever(self) -> None:
        logger.info(
            "Monitor iniciado: %d moedas no CoinGecko, %d pares no DexScreener, ciclo de %ds",
            len(self.config.coingecko_ids),
            len(self.config.dexscreener_pairs),
            self.config.poll_interval_seconds,
        )
        while True:
            try:
                self.run_once()
            except Exception:
                logger.exception("Erro inesperado no ciclo de monitoramento")
            time.sleep(self.config.poll_interval_seconds)

    def run_once(self) -> None:
        quotes = {}
        quotes.update(fetch_coingecko(self.config.coingecko_ids, self.config.vs_currency))
        quotes.update(fetch_dexscreener(self.config.dexscreener_pairs))

        if not quotes:
            logger.warning("Nenhuma cotação obtida neste ciclo")
            return

        for key, quote in quotes.items():
            self._check(key, quote)

    def _check(self, key: str, quote: dict) -> None:
        name = quote["name"]
        price = quote["price"]
        change_24h = quote["change_24h"]

        logger.info("%s: $%s (24h: %+.2f%%)", name, format_price(price), change_24h)

        previous = self.last_prices.get(key)
        self.last_prices[key] = price

        if previous:
            change = (price - previous) / previous * 100
            if abs(change) >= self.config.alert_threshold_percent:
                self._alert(
                    key,
                    "ciclo",
                    f"{'🚀' if change > 0 else '📉'} {name} moveu {change:+.2f}% "
                    f"desde a última verificação — agora em ${format_price(price)}",
                )

        threshold_24h = self.config.alert_threshold_24h_percent
        if threshold_24h and abs(change_24h) >= threshold_24h:
            self._alert(
                key,
                "24h",
                f"{'🚀' if change_24h > 0 else '📉'} {name} está {change_24h:+.2f}% "
                f"em 24h — agora em ${format_price(price)}",
            )

    def _alert(self, key: str, kind: str, message: str) -> None:
        now = time.monotonic()
        last = self.last_alert_at.get((key, kind))
        if last is not None and now - last < self.config.alert_cooldown_seconds:
            return
        self.last_alert_at[(key, kind)] = now
        self.alerts.send(message)


def format_price(price: float) -> str:
    # Memecoins costumam valer frações minúsculas de dólar; mostra casas suficientes
    if price >= 1:
        return f"{price:,.4f}"
    return f"{price:.10f}".rstrip("0")
