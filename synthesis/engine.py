from __future__ import annotations

from synthesis.narrative import build_narrative


class SynthesisEngine:
    def synthesize(self, query: str, observations: list[dict]) -> dict[str, object]:
        successful = [obs for obs in observations if obs.get("ok")]
        failed = [obs for obs in observations if not obs.get("ok")]
        return {
            "query": query,
            "summary": build_narrative(observations),
            "successful_tool_calls": len(successful),
            "failed_tool_calls": len(failed),
            "limitations": [obs.get("error") for obs in failed if obs.get("error")],
        }

