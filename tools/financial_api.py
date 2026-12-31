from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any

from config.settings import get_settings


def _get_json(url: str, timeout: int = 10) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent": "ARA-1/0.2"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = response.read(262145)
        if len(data) > 262144:
            raise ValueError("Provider response exceeded limit")
        return json.loads(data.decode("utf-8"))


def _result(provider: str, symbol: str, url: str) -> dict[str, Any]:
    try:
        data = _get_json(url)
        if not data or (isinstance(data, dict) and any(k in data for k in ("Error Message", "Note", "Information", "error", "Error"))):
            raise ValueError("Empty or invalid provider response")
        return {"ok": True, "ticker": symbol, "provider": provider, "data": data}
    except Exception:
        # Raw provider errors may contain credential-bearing URLs. Never return them.
        return {"ok": False, "ticker": symbol, "provider": provider, "error": f"{provider} data unavailable (provider, entitlement or network error)."}


def fmp_financial_data(args: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    symbol = str(args.get("ticker", "")).upper()
    if not settings.fmp_api_key:
        return {"ok": False, "error": "FMP_API_KEY is not configured", "ticker": symbol}
    endpoint = str(args.get("endpoint", "income-statement"))
    if not re.fullmatch(r"[A-Z0-9.\-]{1,12}", symbol) or endpoint not in {"profile", "income-statement", "earning-call-transcript"}:
        return {"ok": False, "error": "Unsupported FMP request"}
    params = {"symbol": symbol, "apikey": settings.fmp_api_key}
    if endpoint == "income-statement":
        params["limit"] = "1"
    if endpoint == "earning-call-transcript":
        params.update(year=str(args.get("year", "")), quarter=str(args.get("quarter", "")))
    url = f"https://financialmodelingprep.com/stable/{endpoint}?{urllib.parse.urlencode(params)}"
    return _result("fmp", symbol, url)


def alpha_vantage_data(args: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    symbol = str(args.get("ticker", "")).upper()
    if not settings.alpha_vantage_api_key:
        return {"ok": False, "error": "ALPHA_VANTAGE_API_KEY is not configured", "ticker": symbol}
    query = urllib.parse.urlencode({
        "function": args.get("function", "OVERVIEW"),
        "symbol": symbol, "apikey": settings.alpha_vantage_api_key,
    })
    return _result("alpha_vantage", symbol, f"https://www.alphavantage.co/query?{query}")
