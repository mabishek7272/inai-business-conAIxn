"""
Lightweight Redis-backed fixed-window rate limiter.

Reuses the existing Redis instance (no extra dependency). Designed as a FastAPI
dependency so individual endpoints can opt in:

    @router.post("/login", dependencies=[Depends(rate_limit("login", limit=10, window=60))])

Fails open: if Redis is unavailable we allow the request rather than locking users
out, but log the condition so it is observable.
"""
import logging

import redis.asyncio as aioredis
from fastapi import Depends, HTTPException, Request

from .config import settings

logger = logging.getLogger(__name__)

# Single shared connection pool for the limiter.
_redis: aioredis.Redis | None = None


def _get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis


def _client_ip(request: Request) -> str:
    """Resolve the real client IP behind the nginx reverse proxy."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        # Left-most entry is the original client.
        return forwarded.split(",")[0].strip()
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip.strip()
    return request.client.host if request.client else "unknown"


def rate_limit(scope: str, limit: int, window: int):
    """Return a dependency enforcing `limit` requests per `window` seconds per client+scope."""

    async def _dependency(request: Request) -> None:
        ip = _client_ip(request)
        key = f"ratelimit:{scope}:{ip}"
        try:
            redis = _get_redis()
            current = await redis.incr(key)
            if current == 1:
                await redis.expire(key, window)
            if current > limit:
                ttl = await redis.ttl(key)
                retry_after = ttl if ttl and ttl > 0 else window
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests. Please slow down and try again later.",
                    headers={"Retry-After": str(retry_after)},
                )
        except HTTPException:
            raise
        except Exception as exc:  # Redis down / network error -> fail open.
            logger.warning("Rate limiter unavailable for scope %s: %s", scope, exc)

    return _dependency
