from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

SiteProfileStatus = Literal["active", "draft"]


class MediaVocabulary(BaseModel):
    roles: list[str] = Field(default_factory=list)
    collections: list[str] = Field(default_factory=list)


class SiteLocalization(BaseModel):
    admin_locale: str = "en"
    fallback_locale: str = "en"
    enabled_locales: list[str] = Field(default_factory=lambda: ["en"])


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
    localization: SiteLocalization = Field(default_factory=SiteLocalization)
    template_defaults: dict[str, Any] = Field(default_factory=dict)
    setup_questions: list[SetupQuestion] = Field(default_factory=list)

    agent_notes: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class SiteProfileRead(SiteProfileBase):
    id: int
    created_at: datetime
    updated_at: datetime


class SiteProfileUpdate(SiteProfileBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")
