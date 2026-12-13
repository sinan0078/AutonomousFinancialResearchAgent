import re

ALIASES = {
    "microsoft": "MSFT", "apple": "AAPL", "tesla": "TSLA",
    "palantir": "PLTR", "nvidia": "NVDA", "bitwise": "BITW",
    "amazon": "AMZN", "google": "GOOGL", "alphabet": "GOOGL",
}
IGNORE = set("A I US ETF SEC EPS CEO AND OR IN FOR VS THE OF TO IS WHAT HOW WITH RISK STOCK SHOW ME NEWS Q USD DATA ABOUT".split())


def symbols(query: str) -> list[str]:
    found = []
    for token in re.findall(r"(?<![\w-])\$?[a-zA-Z]+(?:\.[a-zA-Z])?\b", query):
        symbol = token.lstrip("$").upper()
        if token.lower() in ALIASES:
            found.append(ALIASES[token.lower()])
        elif symbol in ALIASES.values() or token.startswith("$") or (
            token.isupper() and symbol not in IGNORE
        ):
            if re.fullmatch(r"[A-Z]{1,5}(?:\.[A-Z])?", symbol):
                found.append(symbol)
    return list(dict.fromkeys(found))


def infer_ticker(query: str) -> str:
    return next(iter(symbols(query)), "")
