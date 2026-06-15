from __future__ import annotations

import re


def citation_count(report: str) -> int:
    return len(re.findall(r"https?://|\n\d+\.", report))


def hallucination_risk(report: str, source_texts: list[str]) -> float:
    sentences = [s.strip() for s in re.split(r"[.!?]", report) if len(s.strip()) > 40]
    if not sentences:
        return 0.0
    unsupported = 0
    corpus = " ".join(source_texts).lower()
    for sentence in sentences:
        terms = [term.lower() for term in sentence.split() if len(term) > 6]
        if terms and sum(term in corpus for term in terms) < max(1, len(terms) // 5):
            unsupported += 1
    return unsupported / len(sentences)


def tool_efficiency(successful_calls: int, total_calls: int) -> float:
    return successful_calls / total_calls if total_calls else 0.0


QUALITY_METRICS = [
    "FA-1 numerical_accuracy_rate",
    "FA-2 citation_accuracy",
    "FA-3 temporal_accuracy",
    "FA-4 entity_accuracy",
    "FA-5 hallucination_rate",
    "CO-1 section_coverage",
    "CO-2 source_diversity",
    "CO-3 temporal_coverage",
    "CO-4 risk_factor_coverage",
    "ST-1 logical_flow",
    "ST-2 executive_summary_quality",
    "ST-3 clarity",
    "IN-1 insight_density",
    "IN-2 originality",
    "IN-3 contradiction_resolution",
    "TO-1 tool_efficiency",
    "TO-2 fallback_effectiveness",
    "TO-3 latency",
    "ME-1 memory_relevance",
    "ME-2 memory_reuse",
    "RO-1 graceful_degradation",
]

