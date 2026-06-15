from __future__ import annotations


def infer_ticker(query: str) -> str:
    known = {
        "microsoft": "MSFT",
        "apple": "AAPL",
        "tesla": "TSLA",
        "palantir": "PLTR",
        "nvidia": "NVDA",
        "bitwise": "BITW",
        "bitw": "BITW",
        "amazon": "AMZN",
        "google": "GOOGL",
    }
    lower = query.lower()
    for name, ticker in known.items():
        if name in lower:
            return ticker
    words = [word.strip(".,()").upper() for word in query.split()]
    for word in words:
        if 1 <= len(word) <= 5 and word.isalpha() and word not in {"WHAT", "WITH"}:
            return word
    return ""

