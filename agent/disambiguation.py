from __future__ import annotations


def documented_assumption(query: str) -> str:
    if "banks" in query.lower():
        return "Assumption: interpret 'banks' as large publicly traded US banks and focus on recent sector-level developments."
    return "Assumption: proceed with the most likely public company or sector interpretation based on the query text."

