from __future__ import annotations

from typing import Any

from tools.financial_api import fmp_financial_data


def earnings_transcript(args: dict[str, Any]) -> dict[str, Any]:
    ticker = str(args.get("ticker", "")).upper()
    year = args.get("year", "")
    quarter = str(args.get("quarter", "1")).replace("Q", "")
    result = fmp_financial_data({"ticker": ticker, "endpoint": f"earning_call_transcript/{ticker}?quarter={quarter}&year={year}"})
    if result.get("ok"):
        return result
    return {"ok": False, "ticker": ticker, "error": "Transcript unavailable from configured provider"}

