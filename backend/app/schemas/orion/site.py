from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.orion.shared import DecisionConfidence
from app.schemas.site import SiteTheme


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
