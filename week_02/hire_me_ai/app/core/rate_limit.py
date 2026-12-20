"""Simple per-IP sliding-window rate limiter.

In-memory hai, matlab ek hi server instance ke liye sahi hai.
Kal ko multiple instances chalao to yehi logic Redis par le jana hoga
(jaise Distributed Rate Limiter project me kiya tha) taaki sab
instances ek hi count dekhein.
"""

import threading
import time
from collections import defaultdict, deque

from app.core.config import RATE_LIMIT_MAX_REQUESTS, RATE_LIMIT_WINDOW_SECONDS

_lock = threading.Lock()
_hits: dict[str, deque[float]] = defaultdict(deque)


def check_rate_limit(client_id: str) -> tuple[bool, int]:
    """Return (allowed, retry_after_seconds)."""
    now = time.monotonic()
    window_start = now - RATE_LIMIT_WINDOW_SECONDS

    with _lock:
        hits = _hits[client_id]
        while hits and hits[0] <= window_start:
            hits.popleft()

        if len(hits) >= RATE_LIMIT_MAX_REQUESTS:
            retry_after = int(hits[0] + RATE_LIMIT_WINDOW_SECONDS - now) + 1
            return False, max(retry_after, 1)

        hits.append(now)
        return True, 0


def reset_rate_limits() -> None:
    """Tests ke liye."""
    with _lock:
        _hits.clear()
