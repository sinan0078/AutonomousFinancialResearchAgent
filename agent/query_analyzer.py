from __future__ import annotations


def analyze_query(query: str) -> dict[str, object]:
    lower = query.lower()
    ambiguity = "high" if len(query.split()) < 6 or "banks" in lower else "medium" if "compare" in lower else "low"
    query_type = "comparison" if "compare" in lower else "risk" if "risk" in lower else "earnings" if "earnings" in lower else "profile"
    return {"query_type": query_type, "ambiguity": ambiguity, "requires_disambiguation": ambiguity == "high"}

