from __future__ import annotations

from typing import Any

from tools.financial_api import fmp_financial_data


def earnings_transcript(args: dict[str, Any]) -> dict[str, Any]:
    ticker = str(args.get("ticker", "")).upper()
    year = args.get("year")
    quarter = args.get("quarter")
    if not year or not quarter:
        return {"ok": False, "ticker": ticker, "error": "Transcript requires an explicit year and quarter; automatic latest-transcript discovery is not implemented."}
    return fmp_financial_data({"ticker": ticker, "endpoint": "earning-call-transcript", "year": year, "quarter": quarter})
