from __future__ import annotations

import time
from collections import defaultdict, deque


class UserRateLimit:
    """Sliding-window limit: at most `rate` uses per `per` seconds for each user."""

    def __init__(self, rate: int, per: float, clock=time.monotonic) -> None:
        self.rate = rate
        self.per = per
        self.clock = clock
        self._hits: dict[int, deque[float]] = defaultdict(deque)

    def hit(self, user_id: int) -> float:
        """Record a use. Returns 0 if allowed, otherwise seconds until the user may try again."""
        now = self.clock()
        hits = self._hits[user_id]
        while hits and now - hits[0] >= self.per:
            hits.popleft()
        if len(hits) >= self.rate:
            return self.per - (now - hits[0])
        hits.append(now)
        return 0.0
