from __future__ import annotations

from pydantic import BaseModel, Field


class AdminLanguageUpdate(BaseModel):
    admin_locale: str


class I18nMessagesData(BaseModel):
    locale: str
    fallback_locale: str
    namespaces: list[str] = Field(default_factory=list)
    messages: dict[str, str] = Field(default_factory=dict)
