from __future__ import annotations

from typing import Any


def string_value(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    return ""


def string_list(value: Any) -> list[str]:
    if isinstance(value, str):
        compact = value.strip()
        return [compact] if compact else []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return []
