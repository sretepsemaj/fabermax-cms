from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas._read import StoredChoicesFallback
from app.schemas.i18n import Locale

SiteProfileStatus = Literal["active", "draft"]


class MediaVocabulary(BaseModel):
    roles: list[str] = Field(default_factory=list)
    collections: list[str] = Field(default_factory=list)


class SiteLocalization(BaseModel):
    admin_locale: str = "en"
    fallback_locale: str = "en"
    enabled_locales: list[str] = Field(default_factory=lambda: ["en"])


class SiteLocalizationReplace(BaseModel):
    """Localization in a site-profile PUT body: every field is required."""

    model_config = ConfigDict(extra="forbid")

    admin_locale: Locale
    fallback_locale: Locale
    enabled_locales: list[Locale] = Field(min_length=1)

    @model_validator(mode="after")
    def _admin_locale_is_enabled(self) -> SiteLocalizationReplace:
        # Duplicates add nothing; keep the first occurrence and its order.
        self.enabled_locales = list(dict.fromkeys(self.enabled_locales))
        if self.admin_locale not in self.enabled_locales:
            raise ValueError("admin_locale must be one of enabled_locales")
        return self


class DefaultPageDefinition(BaseModel):
    title: str
    path: str
    template: str


class SetupQuestion(BaseModel):
    key: str
    question: str
    examples: list[str] = Field(default_factory=list)


class SiteProfileBase(BaseModel):
    profile_key: str = "general_website"
    profile_version: str = "1"
    label: str = "General Website"
    description: str = "General website setup."
    status: SiteProfileStatus = "active"

    media_vocabulary: MediaVocabulary = Field(default_factory=MediaVocabulary)
    template_defaults: dict[str, Any] = Field(default_factory=dict)
    setup_questions: list[SetupQuestion] = Field(default_factory=list)

    agent_notes: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class SiteProfileRead(SiteProfileBase, StoredChoicesFallback):
    id: int
    localization: SiteLocalization
    created_at: datetime
    updated_at: datetime


class SiteProfileReplace(SiteProfileBase):
    """PUT body: the whole editable profile. Omitted fields take their defaults."""

    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    localization: SiteLocalizationReplace
