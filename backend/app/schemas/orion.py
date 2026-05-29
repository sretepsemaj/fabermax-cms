from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.site import SiteTheme
from app.schemas.site_profile import AssetVocabulary, DefaultPageDefinition, SetupQuestion


class OrionSiteProfileSummaryRequest(BaseModel):
    message: str = ""
    current_summary: dict[str, object] | None = None


class OrionSiteProfileCapabilities(BaseModel):
    task: str = "site_profile_setup"
    goal: str = ""
    summary_shape: dict[str, object] = Field(default_factory=dict)
    proposal_shape: dict[str, object] = Field(default_factory=dict)
    allowed_templates: list[str] = Field(default_factory=list)
    allowed_asset_roles: list[str] = Field(default_factory=list)
    required_summary_fields: list[str] = Field(default_factory=list)
    deferred_to_site_settings: list[str] = Field(default_factory=list)
    model_instruction: str = ""


class OrionSiteProfileCapabilitiesData(BaseModel):
    capabilities: OrionSiteProfileCapabilities


class OrionSiteProfileSummary(BaseModel):
    admin_message: str = ""
    capabilities: OrionSiteProfileCapabilities | None = None
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)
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


SiteProfileDecisionMode = Literal[
    "site_profile_update",
    "admin_help",
    "off_topic",
    "normal_chat",
]

SiteProfileDecisionOperation = Literal[
    "create_draft",
    "patch_draft",
    "answer_question",
    "redirect_to_step",
    "confirm_draft",
    "unknown",
]

DecisionConfidence = Literal["low", "medium", "high"]


class OrionSiteProfileDecisionRequest(BaseModel):
    message: str = ""
    current_draft: OrionSiteProfileSummary | None = None


class OrionSiteProfileDecision(BaseModel):
    mode: SiteProfileDecisionMode = "normal_chat"
    operation: SiteProfileDecisionOperation = "unknown"
    topic: str | None = None
    answer: str | None = None
    should_change_draft: bool = False
    confidence: DecisionConfidence = "low"
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)


class OrionSiteProfileDecisionData(BaseModel):
    decision: OrionSiteProfileDecision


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
    current_summary: dict[str, object] | None = None


class OrionSiteCapabilities(BaseModel):
    task: str = "site_settings_setup"
    goal: str = ""
    summary_shape: dict[str, object] = Field(default_factory=dict)
    proposal_shape: dict[str, object] = Field(default_factory=dict)
    required_summary_fields: list[str] = Field(default_factory=list)
    model_instruction: str = ""


class OrionSiteCapabilitiesData(BaseModel):
    capabilities: OrionSiteCapabilities


class OrionSiteSummary(BaseModel):
    admin_message: str = ""
    capabilities: OrionSiteCapabilities | None = None
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)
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


SiteDecisionMode = Literal[
    "site_settings_update",
    "admin_help",
    "off_topic",
    "normal_chat",
]

SiteDecisionOperation = Literal[
    "create_draft",
    "patch_draft",
    "answer_question",
    "redirect_to_step",
    "confirm_draft",
    "unknown",
]


class OrionSiteDecisionRequest(BaseModel):
    message: str = ""
    current_draft: OrionSiteSummary | None = None


class OrionSiteDecision(BaseModel):
    mode: SiteDecisionMode = "normal_chat"
    operation: SiteDecisionOperation = "unknown"
    topic: str | None = None
    answer: str | None = None
    should_change_draft: bool = False
    confidence: DecisionConfidence = "low"
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)


class OrionSiteDecisionData(BaseModel):
    decision: OrionSiteDecision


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


class OrionContactBlockCapability(BaseModel):
    type: str
    purpose: str
    fields: list[str] = Field(default_factory=list)
    required_fields: list[str] = Field(default_factory=list)


class OrionContactCapabilities(BaseModel):
    task: str = "contact_page_content"
    goal: str = ""
    template: str = "contact"
    summary_shape: dict[str, object] = Field(default_factory=dict)
    proposal_shape: dict[str, object] = Field(default_factory=dict)
    allowed_blocks: list[OrionContactBlockCapability] = Field(default_factory=list)
    layout_variants: list[str] = Field(default_factory=list)
    required_blocks: list[str] = Field(default_factory=list)
    max_sections: int = 3
    model_instruction: str = ""


class OrionContactCapabilitiesData(BaseModel):
    capabilities: OrionContactCapabilities


class OrionContactSummaryRequest(BaseModel):
    message: str = ""
    page_id: int | None = None
    current_content: dict[str, object] | None = None


class OrionContactSummary(BaseModel):
    template: str = "contact"
    admin_message: str = ""
    page_id: int | None = None
    capabilities: OrionContactCapabilities
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)
    missing_fields: list[str] = Field(default_factory=list)


class OrionContactSummaryData(BaseModel):
    summary: OrionContactSummary


class OrionContactProposalRequest(BaseModel):
    summary: OrionContactSummary
    content: dict[str, object] | None = None


class OrionContactProposal(BaseModel):
    template: str = "contact"
    content: dict[str, object] = Field(default_factory=dict)
    agent_notes: str = ""
    metadata: dict[str, object] = Field(default_factory=dict)


class OrionContactProposalData(BaseModel):
    proposal: OrionContactProposal


class OrionContactApplyRequest(BaseModel):
    page_id: int
    proposal: OrionContactProposal
