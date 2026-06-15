from __future__ import annotations


class CircuitBreaker:
    def __init__(self, threshold: int = 3) -> None:
        self.threshold = threshold
        self.failures: dict[str, int] = {}

    def allow(self, key: str) -> bool:
        return self.failures.get(key, 0) < self.threshold

    def record_success(self, key: str) -> None:
        self.failures[key] = 0

    def record_failure(self, key: str) -> None:
        self.failures[key] = self.failures.get(key, 0) + 1

