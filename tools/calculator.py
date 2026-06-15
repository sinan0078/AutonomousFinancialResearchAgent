from __future__ import annotations

from typing import Any


def calculation_engine(args: dict[str, Any]) -> dict[str, Any]:
    calc_type = str(args.get("calculation_type", "")).lower()
    inputs = args.get("inputs", {}) or {}
    if calc_type == "growth_rate":
        old = float(inputs["old"])
        new = float(inputs["new"])
        return {"ok": True, "calculation_type": calc_type, "result": (new - old) / old if old else None}
    if calc_type == "ratio":
        numerator = float(inputs["numerator"])
        denominator = float(inputs["denominator"])
        return {"ok": True, "calculation_type": calc_type, "result": numerator / denominator if denominator else None}
    if calc_type == "market_cap":
        return {"ok": True, "calculation_type": calc_type, "result": float(inputs["price"]) * float(inputs["shares"])}
    return {"ok": False, "error": f"Unsupported calculation_type: {calc_type}"}

