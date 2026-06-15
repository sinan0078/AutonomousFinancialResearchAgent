from __future__ import annotations

from typing import Any


def fact_checker(args: dict[str, Any]) -> dict[str, Any]:
    claim = str(args.get("claim", ""))
    sources = args.get("sources", []) or []
    claim_terms = {term.lower().strip(".,:;()") for term in claim.split() if len(term) > 3}
    support = []
    for source in sources:
        text = str(source).lower()
        hits = sum(term in text for term in claim_terms)
        if hits:
            support.append({"source_preview": str(source)[:250], "matching_terms": hits})
    confidence = min(1.0, len(support) / 3)
    status = "supported" if confidence >= 0.34 else "unverified"
    return {"ok": True, "claim": claim, "status": status, "confidence": confidence, "evidence": support}

