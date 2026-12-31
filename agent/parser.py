from __future__ import annotations

import re


def infer_ticker(query: str) -> str:
    known = {
        "microsoft": "MSFT", "apple": "AAPL", "tesla": "TSLA",
        "palantir": "PLTR", "nvidia": "NVDA", "bitwise": "BITW",
        "bitw": "BITW", "amazon": "AMZN", "google": "GOOGL",
        "sector 10": "SECI",
    }
    for name, ticker in known.items():
        if re.search(r"\b" + re.escape(name) + r"\b", query, flags=re.IGNORECASE):
            return ticker
    # Preserve capitalization: do not turn ordinary words into stock symbols.
    if re.fullmatch(r"[A-Za-z]{1,5}", query.strip()) and query.strip().isupper():
        return query.strip()
    for word in re.findall(r"\b[A-Z]{1,5}\b", query):
        if word not in {"A", "I", "US", "USA", "SEC", "ETF", "CEO", "GDP", "WHAT", "WITH", "AI", "THE", "FOR", "AND", "ALL", "HOW", "IS", "IN", "OF"}:
            return word
    return ""
