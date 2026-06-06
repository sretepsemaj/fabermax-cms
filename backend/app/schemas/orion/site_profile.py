from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.orion.shared import DecisionConfidence
from app.schemas.site_profile import MediaVocabulary, DefaultPageDefinition, SetupQuestion


class OrionSiteProfileContext(BaseModel):
    task: str = "site_profile_setup"
    goal: str = ""
    summary_shape: dict[str, object] = Field(default_factory=dict)
    proposal_shape: dict[str, object] = Field(default_factory=dict)
    allowed_templates: list[str] = Field(default_factory=list)
    allowed_media_roles: list[str] = Field(default_factory=list)
    required_summary_fields: list[str] = Field(default_factory=list)
    deferred_to_site_config: list[str] = Field(default_factory=list)
    model_instruction: str = ""


class OrionSiteProfileContextData(BaseModel):
    context: OrionSiteProfileContext


class OrionSiteProfileSummary(BaseModel):
    admin_message: str = ""
    context: OrionSiteProfileContext | None = None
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
    suggested_media_roles: list[str] = Field(default_factory=list)
    suggested_collections: list[str] = Field(default_factory=list)
    deferred_to_site_config: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)


SiteProfileDecisionMode = Literal[
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
    "off_topic",
]


class OrionSiteProfileDecisionRequest(BaseModel):
    message: str = ""
    current_draft: OrionSiteProfileSummary | None = None
    card_key: str | None = None
    current_card_draft: dict[str, object] | None = None


class OrionSiteProfileDecision(BaseModel):
    mode: SiteProfileDecisionMode = "off_topic"
    card_key: str | None = None
    target_card_key: str | None = None
    target_domain_key: str | None = None
    offer_navigation: bool = False
    topic: str | None = None
    answer: str | None = None
    reason: str | None = None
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
    media_vocabulary: MediaVocabulary = Field(default_factory=MediaVocabulary)
    enabled_templates: list[str] = Field(default_factory=list)
    default_pages: list[DefaultPageDefinition] = Field(default_factory=list)
    setup_questions: list[SetupQuestion] = Field(default_factory=list)
    agent_notes: str = ""
    metadata: dict[str, object] = Field(default_factory=dict)


class OrionSiteProfileProposalData(BaseModel):
    proposal: OrionSiteProfileProposal


class OrionSiteProfilePostProposalRequest(BaseModel):
    message: str = ""
    current_summary: OrionSiteProfileSummary | dict[str, object] | None = None
    card_key: str | None = None
    current_card_draft: dict[str, object] | None = None


class OrionSiteProfilePostProposalData(BaseModel):
    summary: OrionSiteProfileSummary
    proposal: OrionSiteProfileProposal


class OrionSiteProfileApplyRequest(BaseModel):
    proposal: OrionSiteProfileProposal
