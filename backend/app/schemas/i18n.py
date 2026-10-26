from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class AdminLanguageUpdate(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    admin_locale: str


class I18nMessagesData(BaseModel):
    locale: str
    fallback_locale: str
    namespaces: list[str] = Field(default_factory=list)
    messages: dict[str, str] = Field(default_factory=dict)
