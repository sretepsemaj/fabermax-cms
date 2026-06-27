from __future__ import annotations

from typing import Literal

from pydantic import AliasChoices, BaseModel, Field

from app.schemas.orion.shared import DecisionConfidence
from app.schemas.site_profile import DefaultPageDefinition


class OrionSiteProfileContext(BaseModel):
    task: str = "site_profile_setup"
    goal: str = ""
    summary_shape: dict[str, object] = Field(default_factory=dict)
    proposal_shape: dict[str, object] = Field(default_factory=dict)
    field_catalog: dict[str, object] = Field(default_factory=dict)
    allowed_templates: list[str] = Field(default_factory=list)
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
    site_profile_type_key: str = Field(default="", validation_alias=AliasChoices("site_profile_type_key", "starter_category_key"))
    site_type: str = ""
    business_type: str = ""
    primary_work: str = Field(default="", validation_alias=AliasChoices("primary_work", "work"))
    audience: str = ""
    suggested_templates: list[str] = Field(default_factory=list)
    suggested_default_pages: list[str] = Field(default_factory=list)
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
    workflow_id: str | None = None


class OrionSiteProfileDecision(BaseModel):
    mode: SiteProfileDecisionMode = "off_topic"
    domain_key: str = "site_profile"
    card_key: str | None = None
    target_card_key: str | None = None
    target_domain_key: str | None = None
    offer_navigation: bool = False
    topic: str | None = None
    answer: str | None = None
    message: str = ""
    proposal_task: str = ""
    reason: str | None = None
    should_change_draft: bool = False
    confidence: DecisionConfidence = "low"
    model_status: str = "not_configured"
    model_input: dict[str, object] | None = None
    request_id: str | None = None
    workflow_id: str | None = None


class OrionSiteProfileDecisionData(BaseModel):
    decision: OrionSiteProfileDecision


class OrionSiteProfileProposal(BaseModel):
    profile_key: str = "general_website"
    profile_version: str = "1"
    label: str = "General Website"
    description: str = "General website setup."
    status: str = "active"
    is_active: bool = True
    enabled_templates: list[str] = Field(default_factory=list)
    default_pages: list[DefaultPageDefinition] = Field(default_factory=list)
    agent_notes: str = ""
    metadata: dict[str, object] = Field(default_factory=dict)


class OrionSiteProfileProposalRequest(BaseModel):
    message: str = ""
    current_summary: OrionSiteProfileSummary | dict[str, object] | None = None
    domain_key: str | None = None
    card_key: str | None = None
    topic: str | None = None
    proposal_task: str | None = None
    current_card_draft: dict[str, object] | None = None
    workflow_id: str | None = None


class OrionSiteProfileProposalData(BaseModel):
    summary: OrionSiteProfileSummary
    proposal: OrionSiteProfileProposal
