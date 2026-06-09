from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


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
    status: str = "active"
    is_active: bool = True

    media_vocabulary: MediaVocabulary = Field(default_factory=MediaVocabulary)
    localization: SiteLocalization = Field(default_factory=SiteLocalization)
    enabled_templates: list[str] = Field(default_factory=list)
    default_pages: list[DefaultPageDefinition] = Field(default_factory=list)
    template_defaults: dict[str, Any] = Field(default_factory=dict)
    setup_questions: list[SetupQuestion] = Field(default_factory=list)

    agent_notes: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class SiteProfileRead(SiteProfileBase):
    id: int
    created_at: datetime
    updated_at: datetime


class SiteProfileUpdate(SiteProfileBase):
    pass
