from __future__ import annotations

from dataclasses import dataclass


RELIABILITY = {
    "sec": 1.0,
    "financial_api": 0.9,
    "earnings_transcript": 0.75,
    "major_news": 0.65,
    "web": 0.5,
    "social": 0.25,
    "unknown": 0.35,
}


@dataclass
class Claim:
    text: str
    value: str
    source_type: str = "unknown"


def resolve_conflict(claims: list[Claim]) -> dict[str, object]:
    if not claims:
        return {"resolved_value": None, "rationale": "No claims supplied."}
    ranked = sorted(claims, key=lambda claim: RELIABILITY.get(claim.source_type, 0.35), reverse=True)
    chosen = ranked[0]
    return {
        "resolved_value": chosen.value,
        "chosen_claim": chosen.text,
        "source_type": chosen.source_type,
        "rationale": f"Selected highest-reliability source tier: {chosen.source_type}.",
        "alternatives": [claim.__dict__ for claim in ranked[1:]],
    }

