from __future__ import annotations

from typing import Any

I18N_KEYS = {"locale", "fallback_locale", "namespaces", "messages"}


def assert_i18n_messages_contract(data: Any) -> None:
    """Admin UI messages as returned by GET /api/admin/v1/i18n."""
    assert isinstance(data, dict), "i18n data must be an object"
    assert set(data.keys()) == I18N_KEYS, f"i18n keys mismatch: {set(data.keys())}"

    assert isinstance(data["locale"], str) and data["locale"]
    assert isinstance(data["fallback_locale"], str) and data["fallback_locale"]

    assert isinstance(data["namespaces"], list)
    for namespace in data["namespaces"]:
        assert isinstance(namespace, str), "namespaces must be strings"

    assert isinstance(data["messages"], dict)
    for key, value in data["messages"].items():
        assert isinstance(key, str) and isinstance(value, str), (
            f"message {key!r} must map a string key to a string"
        )
