from __future__ import annotations

from fastapi import HTTPException

from app.services.assets._strings import slugify


def parse_bool_form(value: object) -> bool:
    if value is None:
        return False

    if isinstance(value, bool):
        return value

    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def normalize_status(value: object) -> str:
    status = str(value or "draft").strip().lower()

    if status not in {"draft", "published", "archived"}:
        raise HTTPException(400, "Invalid asset status")

    return status


def patch_string(
    patch: dict,
    key: str,
    current_value: object,
    *,
    strip: bool = True,
) -> str | None:
    """
    True patch behavior:
    - missing key keeps current value
    - explicit None keeps current value
    - empty string clears nullable field
    """
    if key not in patch or patch.get(key) is None:
        if current_value is None:
            return None
        value = str(current_value)
    else:
        value = str(patch.get(key))

    return value.strip() if strip else value


def patch_slug_string(patch: dict, key: str, current_value: object) -> str | None:
    value = patch_string(patch, key, current_value)

    if value is None:
        return None

    normalized = slugify(value)
    return normalized or None

