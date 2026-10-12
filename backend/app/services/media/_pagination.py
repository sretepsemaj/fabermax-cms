from __future__ import annotations


def safe_limit(value: int, *, default: int = 24, maximum: int = 100) -> int:
    try:
        limit = int(value)
    except (TypeError, ValueError, OverflowError):
        limit = default

    if limit <= 0:
        return default

    return min(limit, maximum)


def safe_offset(value: int, *, default: int = 0) -> int:
    try:
        offset = int(value)
    except (TypeError, ValueError, OverflowError):
        offset = default

    return max(0, offset)

