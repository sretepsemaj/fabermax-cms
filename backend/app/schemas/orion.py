from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.site import SiteTheme
from app.schemas.site_profile import AssetVocabulary, DefaultPageDefinition, SetupQuestion


class OrionSiteProfileSummaryRequest(BaseModel):
    message: str = ""


class OrionSiteProfileSummary(BaseModel):
    suggested_profile_key: str = ""
    site_type: str = ""
    business_type: str = ""
    work: str = ""
    audience: str = ""
    tone: list[str] = Field(default_factory=list)
    suggested_templates: list[str] = Field(default_factory=list)
    suggested_default_pages: list[str] = Field(default_factory=list)
    suggested_asset_roles: list[str] = Field(default_factory=list)
    suggested_collections: list[str] = Field(default_factory=list)
    deferred_to_site_settings: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)


class OrionSiteProfileSummaryData(BaseModel):
    summary: OrionSiteProfileSummary


class OrionSiteProfileProposalRequest(BaseModel):
    summary: OrionSiteProfileSummary


class OrionSiteProfileProposal(BaseModel):
    profile_key: str = "artist_portfolio"
    profile_version: str = "1"
    label: str = "Artist Portfolio"
    description: str = ""
    status: str = "active"
    is_active: bool = True
    asset_vocabulary: AssetVocabulary = Field(default_factory=AssetVocabulary)
    enabled_templates: list[str] = Field(default_factory=list)
    default_pages: list[DefaultPageDefinition] = Field(default_factory=list)
    setup_questions: list[SetupQuestion] = Field(default_factory=list)
    agent_notes: str = ""
    metadata: dict[str, object] = Field(default_factory=dict)


class OrionSiteProfileProposalData(BaseModel):
    proposal: OrionSiteProfileProposal


class OrionSiteProfileApplyRequest(BaseModel):
    proposal: OrionSiteProfileProposal


class OrionSiteSummaryRequest(BaseModel):
    message: str = ""


class OrionSiteSummary(BaseModel):
    site_name: str = ""
    short_description: str = ""
    logo_preference: str = ""
    style_words: list[str] = Field(default_factory=list)
    color_preferences: list[str] = Field(default_factory=list)
    font_preference: str = ""
    seo_title: str = ""
    seo_description: str = ""
    missing_fields: list[str] = Field(default_factory=list)


class OrionSiteSummaryData(BaseModel):
    summary: OrionSiteSummary


class OrionSiteProposalRequest(BaseModel):
    summary: OrionSiteSummary


class OrionSiteProposal(BaseModel):
    site_name: str = ""
    site_name_font: str | None = None
    logo_path: str | None = None
    primary_font: str | None = None
    theme: SiteTheme | None = None
    default_seo_title: str | None = None
    default_seo_description: str | None = None
    agent_notes: str = ""
    metadata: dict[str, object] = Field(default_factory=dict)


class OrionSiteProposalData(BaseModel):
    proposal: OrionSiteProposal


class OrionSiteApplyRequest(BaseModel):
    proposal: OrionSiteProposal
