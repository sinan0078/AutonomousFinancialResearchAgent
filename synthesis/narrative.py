from __future__ import annotations


def build_narrative(observations: list[dict]) -> str:
    if not observations:
        return "No observations were available for synthesis."
    lines = []
    for obs in observations:
        tool = obs.get("tool", "unknown_tool")
        status = "successful" if obs.get("ok", False) else "failed"
        lines.append(f"- {tool}: {status}.")
    return "\n".join(lines)

