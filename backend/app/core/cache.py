from __future__ import annotations

from dataclasses import dataclass
import threading
import time
from typing import Any


@dataclass(frozen=True)
class _CacheEntry:
    value: Any
    expires_at: float


_lock = threading.Lock()
_cache: dict[str, _CacheEntry] = {}


def get(key: str) -> Any | None:
    now = time.time()
    with _lock:
        entry = _cache.get(key)
        if entry is None:
            return None
        if entry.expires_at <= now:
            _cache.pop(key, None)
            return None
        return entry.value


def set(key: str, value: Any, ttl_seconds: int) -> None:
    ttl = int(ttl_seconds)
    if ttl <= 0:
        delete(key)
        return

    expires_at = time.time() + ttl
    with _lock:
        _cache[key] = _CacheEntry(value=value, expires_at=expires_at)


def delete(key: str) -> None:
    with _lock:
        _cache.pop(key, None)
