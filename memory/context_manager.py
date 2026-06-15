from __future__ import annotations


class ContextManager:
    def __init__(self, max_chars: int = 24000) -> None:
        self.max_chars = max_chars
        self.items: list[str] = []

    def add(self, text: str) -> None:
        self.items.append(text)
        self._compact()

    def render(self) -> str:
        return "\n\n".join(self.items)

    def _compact(self) -> None:
        while len(self.render()) > self.max_chars and len(self.items) > 1:
            first = self.items.pop(0)
            self.items.insert(0, f"[Earlier context summarized] {first[:1000]}")
            if len(self.render()) <= self.max_chars:
                break

