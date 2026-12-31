from __future__ import annotations

from typing import Any

from tools.financial_api import fmp_financial_data


def peer_comparison(args: dict[str, Any]) -> dict[str, Any]:
    ticker = str(args.get("ticker", "")).upper()
    peers = args.get("peers") or []
    profile = fmp_financial_data({"ticker": ticker, "endpoint": "profile"})
    peer_profiles = [fmp_financial_data({"ticker": peer, "endpoint": "profile"}) for peer in peers]
    return {"ok": bool(profile.get("ok") and all(p.get("ok") for p in peer_profiles)), "error": "One or more peer profiles unavailable" if not (profile.get("ok") and all(p.get("ok") for p in peer_profiles)) else None, "ticker": ticker, "company": profile, "peers": peer_profiles}

