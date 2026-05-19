from __future__ import annotations

import json
from pathlib import Path
from typing import Any


I18N_ROOT = Path(__file__).resolve().parents[2] / "i18n"


def _clean_locale(value: str | None) -> str:
    normalized = str(value or "").strip().lower()
    return normalized or "en"


def _clean_namespace(value: str) -> str:
    parts = [
        part.strip().lower()
        for part in str(value or "").replace(".", "/").split("/")
        if part.strip()
    ]
    safe_parts = [
        part
        for part in parts
        if part.replace("_", "").replace("-", "").isalnum()
    ]
    return "/".join(safe_parts)


def _read_namespace(locale: str, namespace: str) -> dict[str, Any]:
    cleaned_locale = _clean_locale(locale)
    cleaned_namespace = _clean_namespace(namespace)
    if not cleaned_namespace:
        return {}

    path = I18N_ROOT / cleaned_locale / f"{cleaned_namespace}.json"
    if not path.is_file():
        return {}

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    return data if isinstance(data, dict) else {}


def load_i18n_messages(
    *,
    locale: str,
    fallback_locale: str,
    namespaces: list[str],
) -> dict[str, str]:
    messages: dict[str, str] = {}
    active_locale = _clean_locale(locale)
    fallback = _clean_locale(fallback_locale)

    for namespace in namespaces:
        namespace_messages: dict[str, Any] = {}
        namespace_messages.update(_read_namespace(fallback, namespace))
        if active_locale != fallback:
            namespace_messages.update(_read_namespace(active_locale, namespace))

        for key, value in namespace_messages.items():
            if isinstance(key, str) and isinstance(value, str):
                messages[key] = value

    return messages
