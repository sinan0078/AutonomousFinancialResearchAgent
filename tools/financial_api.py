from __future__ import annotations

import json
import urllib.parse
import urllib.request
from typing import Any

from config.settings import get_settings


def _get_json(url: str, timeout: int = 20) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent": "ARA-1/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def fmp_financial_data(args: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    symbol = str(args.get("ticker", "")).upper()
    if not settings.fmp_api_key:
        return {"ok": False, "error": "FMP_API_KEY is not configured", "ticker": symbol}
    endpoint = args.get("endpoint", "profile")
    safe_endpoint = urllib.parse.quote(str(endpoint).strip("/"))
    url = f"https://financialmodelingprep.com/api/v3/{safe_endpoint}/{symbol}?apikey={settings.fmp_api_key}"
    return {"ok": True, "ticker": symbol, "provider": "fmp", "data": _get_json(url)}


def alpha_vantage_data(args: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    symbol = str(args.get("ticker", "")).upper()
    if not settings.alpha_vantage_api_key:
        return {"ok": False, "error": "ALPHA_VANTAGE_API_KEY is not configured", "ticker": symbol}
    function = args.get("function", "OVERVIEW")
    query = urllib.parse.urlencode({
        "function": function,
        "symbol": symbol,
        "apikey": settings.alpha_vantage_api_key,
    })
    return {"ok": True, "ticker": symbol, "provider": "alpha_vantage", "data": _get_json(f"https://www.alphavantage.co/query?{query}")}

