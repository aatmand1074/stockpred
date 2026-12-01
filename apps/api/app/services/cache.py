from __future__ import annotations
import time
from typing import Any


class TTLCache:
    """In-memory TTL cache. Swap _store/get/set for Redis calls to go live."""

    def __init__(self, default_ttl: int = 60) -> None:
        self._store: dict[str, tuple[Any, float]] = {}
        self.default_ttl = default_ttl

    def get(self, key: str) -> Any | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if time.monotonic() > expires_at:
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        expires_at = time.monotonic() + (ttl if ttl is not None else self.default_ttl)
        self._store[key] = (value, expires_at)

    def delete(self, key: str) -> None:
        self._store.pop(key, None)

    def clear(self) -> None:
        self._store.clear()


class RedisTTLCache:
    """Redis-backed cache with the same interface as TTLCache.

    Values are pickled — only ever cache our own Pydantic models here.
    """

    def __init__(self, redis_url: str, prefix: str, default_ttl: int = 60) -> None:
        import redis  # lazy: only needed when REDIS_URL is configured

        self._client = redis.Redis.from_url(redis_url)
        self._prefix = prefix
        self.default_ttl = default_ttl

    def _key(self, key: str) -> str:
        return f"{self._prefix}:{key}"

    def get(self, key: str) -> Any | None:
        import pickle

        try:
            raw = self._client.get(self._key(key))
        except Exception:
            return None
        return pickle.loads(raw) if raw is not None else None

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        import pickle

        try:
            self._client.set(self._key(key), pickle.dumps(value),
                             ex=ttl if ttl is not None else self.default_ttl)
        except Exception:
            pass  # cache failures must never break requests

    def delete(self, key: str) -> None:
        try:
            self._client.delete(self._key(key))
        except Exception:
            pass

    def clear(self) -> None:
        try:
            for k in self._client.scan_iter(f"{self._prefix}:*"):
                self._client.delete(k)
        except Exception:
            pass


def _make_cache(prefix: str, default_ttl: int) -> Any:
    from app.config import get_settings

    redis_url = get_settings().REDIS_URL
    if redis_url:
        try:
            return RedisTTLCache(redis_url, prefix, default_ttl)
        except Exception:
            pass  # fall back to in-memory if Redis is unreachable/not installed
    return TTLCache(default_ttl=default_ttl)


# Module-level singletons — one per data type with appropriate TTLs
quote_cache = _make_cache("quote", 30)
search_cache = _make_cache("search", 60)
candles_cache = _make_cache("candles", 300)
forecast_cache = _make_cache("forecast", 300)
sentiment_cache = _make_cache("sentiment", 120)
