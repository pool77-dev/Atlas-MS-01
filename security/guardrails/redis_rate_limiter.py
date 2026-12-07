import hashlib
import time
import uuid


_SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local cutoff = tonumber(ARGV[2])
local max_requests = tonumber(ARGV[3])
local window_ms = tonumber(ARGV[4])
local member = ARGV[5]
redis.call('ZREMRANGEBYSCORE', key, '-inf', cutoff)
local count = redis.call('ZCARD', key)
if count >= max_requests then
    redis.call('PEXPIRE', key, window_ms)
    return 0
end
redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window_ms)
return 1
"""


class RedisRateLimiter:
    """Atomic shared sliding-window limiter. Redis failure always denies."""

    def __init__(self, policy_store, client=None, host=None, port=6379,
                 password=None, db=0, key_prefix="atlas:guardrails:rate"):
        self.policy_store = policy_store
        self.client = client
        self.key_prefix = key_prefix
        self.last_error = None
        if self.client is None:
            try:
                import redis
            except ImportError as exc:
                raise RuntimeError(
                    "Redis rate limiting requires the 'redis' Python package"
                ) from exc
            if not host:
                raise ValueError("REDIS_HOST is required; no local fallback is allowed")
            self.client = redis.Redis(
                host=host, port=int(port), password=password, db=int(db),
                socket_connect_timeout=1, socket_timeout=1,
                health_check_interval=30,
            )

    def check(self, action, principal="atlas-default"):
        config = (
            self.policy_store.rate_limits.get("limits", {}).get(action)
        )
        if not config:
            return True
        try:
            maximum = int(config["max_requests"])
            window = int(config["window_seconds"])
            if maximum <= 0 or window <= 0:
                return False
            now_ms = int(time.time() * 1000)
            principal_hash = hashlib.sha256(
                str(principal or "atlas-default").encode("utf-8")
            ).hexdigest()
            key = f"{self.key_prefix}:{principal_hash}:{action}"
            allowed = self.client.eval(
                _SLIDING_WINDOW_LUA, 1, key, now_ms,
                now_ms - window * 1000, maximum, window * 1000,
                f"{now_ms}:{uuid.uuid4().hex}",
            )
            self.last_error = None
            return int(allowed) == 1
        except Exception as exc:
            self.last_error = type(exc).__name__
            return False

    def close(self):
        close = getattr(self.client, "close", None)
        if callable(close):
            close()
