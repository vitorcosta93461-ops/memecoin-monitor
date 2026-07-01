"""Fontes de preço: CoinGecko (moedas clássicas) e DexScreener (pares de DEX).

Ambas as APIs são gratuitas e não exigem chave.
"""

import logging

import requests

logger = logging.getLogger(__name__)

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"
DEXSCREENER_URL = "https://api.dexscreener.com/latest/dex/pairs"

REQUEST_TIMEOUT = 15


def fetch_coingecko(ids: list, vs_currency: str = "usd") -> dict:
    """Busca preço e variação 24h das moedas no CoinGecko.

    Retorna {id: {"name", "price", "change_24h"}}.
    """
    if not ids:
        return {}

    try:
        response = requests.get(
            COINGECKO_URL,
            params={
                "ids": ",".join(ids),
                "vs_currencies": vs_currency,
                "include_24hr_change": "true",
            },
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        logger.warning("Falha ao consultar CoinGecko: %s", exc)
        return {}

    results = {}
    for coin_id, values in data.items():
        price = values.get(vs_currency)
        if price is None:
            continue
        results[coin_id] = {
            "name": coin_id,
            "price": float(price),
            "change_24h": float(values.get(f"{vs_currency}_24h_change") or 0.0),
        }
    return results


def fetch_dexscreener(pairs: list) -> dict:
    """Busca preço e variação 24h de pares de DEX no DexScreener.

    Cada item de `pairs` deve estar no formato "chain/pairAddress".
    Retorna {"chain/pairAddress": {"name", "price", "change_24h"}}.
    """
    results = {}
    for pair in pairs:
        try:
            chain, address = pair.split("/", 1)
        except ValueError:
            logger.warning("Par DexScreener inválido (esperado 'chain/endereco'): %s", pair)
            continue

        try:
            response = requests.get(
                f"{DEXSCREENER_URL}/{chain}/{address}",
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            logger.warning("Falha ao consultar DexScreener (%s): %s", pair, exc)
            continue

        pair_data = (data.get("pairs") or [None])[0]
        if not pair_data or pair_data.get("priceUsd") is None:
            logger.warning("DexScreener não retornou dados para %s", pair)
            continue

        base = pair_data.get("baseToken") or {}
        symbol = base.get("symbol") or pair
        change_24h = (pair_data.get("priceChange") or {}).get("h24") or 0.0
        results[pair] = {
            "name": symbol,
            "price": float(pair_data["priceUsd"]),
            "change_24h": float(change_24h),
        }
    return results
