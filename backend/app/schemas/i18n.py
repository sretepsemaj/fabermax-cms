from __future__ import annotations

from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field


def _normalize_locale(value: Any) -> Any:
    return value.strip().lower() if isinstance(value, str) else value


# A locale code as sent by a client: compared case-insensitively, stored lower case.
# Whether the locale exists or is enabled is a service rule (services/i18n/locales.py).
Locale = Annotated[str, BeforeValidator(_normalize_locale), Field(min_length=1, max_length=20)]


class AdminLanguageUpdate(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    admin_locale: Locale


class I18nMessagesRead(BaseModel):
    locale: str
    fallback_locale: str
    namespaces: list[str] = Field(default_factory=list)
    messages: dict[str, str] = Field(default_factory=dict)
