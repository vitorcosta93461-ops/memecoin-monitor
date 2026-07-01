"""Carregamento de configuração a partir de config.json e variáveis de ambiente."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"


@dataclass
class Config:
    # Moedas clássicas monitoradas via CoinGecko (ids da API do CoinGecko)
    coingecko_ids: list = field(default_factory=lambda: [
        "dogecoin",
        "shiba-inu",
        "pepe",
        "bonk",
        "dogwifcoin",
        "floki",
    ])
    # Pares de DEX monitorados via DexScreener, no formato "chain/pairAddress".
    # Exemplo: "solana/8sLbNZoA1cfnvMJLPfp98ZLAnFSYCFApfJKMbiXNLwxj" (SOL/USDC na Raydium)
    dexscreener_pairs: list = field(default_factory=list)
    # Intervalo entre verificações, em segundos
    poll_interval_seconds: int = 60
    # Variação percentual (em relação à última leitura) que dispara alerta
    alert_threshold_percent: float = 5.0
    # Variação percentual em 24h que dispara alerta (0 desativa)
    alert_threshold_24h_percent: float = 20.0
    # Tempo mínimo entre alertas repetidos da mesma moeda, em segundos
    alert_cooldown_seconds: int = 900
    # Moeda de referência para preços
    vs_currency: str = "usd"

    # Credenciais de alerta — preferencialmente via variáveis de ambiente
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    discord_webhook_url: str = ""


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> Config:
    config = Config()

    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        for key, value in data.items():
            if hasattr(config, key):
                setattr(config, key, value)

    # Variáveis de ambiente têm prioridade sobre o arquivo (bom para deploy 24/7)
    config.telegram_bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", config.telegram_bot_token)
    config.telegram_chat_id = os.environ.get("TELEGRAM_CHAT_ID", config.telegram_chat_id)
    config.discord_webhook_url = os.environ.get("DISCORD_WEBHOOK_URL", config.discord_webhook_url)

    return config
