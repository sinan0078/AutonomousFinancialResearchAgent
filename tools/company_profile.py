from __future__ import annotations

from typing import Any

from tools.financial_api import fmp_financial_data, alpha_vantage_data


def company_profile(args: dict[str, Any]) -> dict[str, Any]:
    primary = fmp_financial_data({"ticker": args.get("ticker"), "endpoint": "profile"})
    if primary.get("ok"):
        return primary
    fallback = alpha_vantage_data({"ticker": args.get("ticker"), "function": "OVERVIEW"})
    fallback["fallback_for"] = "fmp_profile"
    return fallback

