import os
import uuid
from pathlib import Path

from security.guardrails.policy import PolicyStore
from security.guardrails.redis_rate_limiter import RedisRateLimiter


def main():
    host = os.environ.get("REDIS_HOST")
    password = os.environ.get("REDIS_PASSWORD")
    if not host:
        raise SystemExit("REDIS_HOST no configurado")
    import redis
    client = redis.Redis(
        host=host, port=int(os.environ.get("REDIS_PORT", "6379")),
        password=password, db=0, socket_connect_timeout=2, socket_timeout=2,
    )
    client.ping()
    policy = PolicyStore(Path("/home/atlas/atlas/security/policies"))
    principal = "redis-smoke-" + uuid.uuid4().hex
    limiter_a = RedisRateLimiter(policy, client=client)
    limiter_b = RedisRateLimiter(policy, client=client)
    # model.generate is configured for 30 requests per 60 seconds.
    for index in range(30):
        if not limiter_a.check("model.generate", principal):
            raise SystemExit(f"Falló antes del límite: intento {index + 1}")
    if limiter_b.check("model.generate", principal):
        raise SystemExit("ERROR: Redis no compartió el límite entre instancias")
    print("OK: Redis responde y el límite se comparte entre instancias.")
    client.close()


if __name__ == "__main__":
    main()
