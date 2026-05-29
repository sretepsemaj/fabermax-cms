from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.orion.shared import DecisionConfidence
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
