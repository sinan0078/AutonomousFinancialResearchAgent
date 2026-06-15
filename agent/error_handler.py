from __future__ import annotations

import time
from typing import Callable, TypeVar


T = TypeVar("T")


def retry(operation: Callable[[], T], attempts: int = 3, base_delay: float = 0.5) -> T:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return operation()
        except Exception as exc:
            last_error = exc
            time.sleep(base_delay * (2 ** attempt))
    assert last_error is not None
    raise last_error

