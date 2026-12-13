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
    params = {"symbol": symbol, "apikey": settings.fmp_api_key}
    if endpoint == "earning-call-transcript":
        params.update(year=args["year"], quarter=args["quarter"])
    elif endpoint == "income-statement":
        params.update(period="annual", limit=2)
    url = f"https://financialmodelingprep.com/stable/{endpoint}?" + urllib.parse.urlencode(params)
    return _response("fmp", symbol, url)


def _response(provider, symbol, url):
    try:
        data = _get_json(url)
    except (OSError, ValueError):
        data = None
    rows = data if isinstance(data, list) else [data]
    if not rows or any(
        not isinstance(row, dict) or not row or
        {"Note", "Information", "Error Message", "error"}.intersection(row) or
        str(row.get("symbol") or row.get("Symbol") or "").upper() != symbol
        for row in rows
    ):
        return {"ok": False, "ticker": symbol, "error": f"{provider}: no valid records for {symbol}"}
    return {"ok": True, "ticker": symbol, "provider": provider, "data": data}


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
    return _response("alpha_vantage", symbol, f"https://www.alphavantage.co/query?{query}")
