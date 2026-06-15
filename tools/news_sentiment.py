from __future__ import annotations

from typing import Any


POSITIVE = {"growth", "beat", "profit", "strong", "increase", "record", "improved"}
NEGATIVE = {"risk", "loss", "decline", "miss", "weak", "lawsuit", "fall", "failure"}


def news_sentiment(args: dict[str, Any]) -> dict[str, Any]:
    text = str(args.get("text") or args.get("query") or "").lower()
    positive = sum(word in text for word in POSITIVE)
    negative = sum(word in text for word in NEGATIVE)
    score = positive - negative
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return {"ok": True, "sentiment": label, "score": score, "positive_hits": positive, "negative_hits": negative}

