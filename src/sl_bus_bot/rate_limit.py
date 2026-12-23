from collections import defaultdict
import time


class RateLimiter:
    def __init__(self, limit: int = 10, window_sec: int = 60) -> None:
        self.limit = limit
        self.window_sec = window_sec
        self._requests: dict[int, list[float]] = defaultdict(list)

    def is_limited(self, user_id: int) -> bool:
        now = time.time()
        recent = [t for t in self._requests[user_id] if now - t < self.window_sec]
        self._requests[user_id] = recent
        if len(recent) >= self.limit:
            return True
        recent.append(now)
        return False

    def reset(self) -> None:
        self._requests.clear()
