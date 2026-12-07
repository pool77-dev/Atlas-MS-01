import time
from collections import defaultdict, deque


class RateLimiter:
    """In-process sliding-window limiter, scoped by principal and action."""

    def __init__(self, policy_store):
        self.policy_store = policy_store
        self.requests = defaultdict(deque)

    def check(self, action: str, principal: str = "atlas-default") -> bool:
        config = (
            self.policy_store.rate_limits
            .get("limits", {})
            .get(action)
        )
        if not config:
            return True

        max_requests = int(config["max_requests"])
        window_seconds = int(config["window_seconds"])
        if max_requests <= 0 or window_seconds <= 0:
            return False

        key = (str(principal or "atlas-default"), action)
        now = time.monotonic()
        history = self.requests[key]

        while history and now - history[0] >= window_seconds:
            history.popleft()

        if len(history) >= max_requests:
            return False

        history.append(now)
        return True
