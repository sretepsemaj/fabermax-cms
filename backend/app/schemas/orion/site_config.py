from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.orion.shared import DecisionConfidence
from app.schemas.site_config import SiteTheme


class OrionSiteSummaryRequest(BaseModel):
    message: str = ""
    current_summary: dict[str, object] | None = None
    card_key: str | None = None
    current_card_draft: dict[str, object] | None = None


class OrionSiteContext(BaseModel):
    task: str = "site_config_setup"
    goal: str = ""
    summary_shape: dict[str, object] = Field(default_factory=dict)
    proposal_shape: dict[str, object] = Field(default_factory=dict)
    field_catalog: dict[str, Any] = Field(default_factory=dict)
    required_summary_fields: list[str] = Field(default_factory=list)
    model_instruction: str = ""


class OrionSiteContextData(BaseModel):
    context: OrionSiteContext


class OrionSiteSummary(BaseModel):
    admin_message: str = ""
    context: OrionSiteContext | None = None
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)
    site_name: str = ""
    short_description: str = ""
    logo_preference: str = Field(
        default="",
        deprecated=True,
        description="Legacy branding preference flag. Prefer explicit logo_path/logo_alt_text and card-owned branding inputs.",
    )
    logo_path: str = ""
    logo_alt_text: str = ""
    site_name_font: str = Field(
        default="",
        deprecated=True,
        description="Legacy typography mirror. Prefer brand_font as the Typography card-owned brand font field.",
    )
    brand_font: str = ""
    style_words: list[str] = Field(
        default_factory=list,
        deprecated=True,
        description="Legacy theme guidance list retained for patch-era and migration compatibility.",
    )
    color_preferences: list[str] = Field(
        default_factory=list,
        deprecated=True,
        description="Legacy theme color preference list retained for patch-era and migration compatibility.",
    )
    font_preference: str = Field(
        default="",
        deprecated=True,
        description="Legacy primary font preference mirror. Prefer primary_font.",
    )
    primary_font: str = ""
    nav_font: str = ""
    primary_color: str = ""
    accent_color: str = ""
    theme_mode: str = ""
    page_bg: str = ""
    page_panel: str = ""
    page_text: str = ""
    page_text_muted: str = ""
    page_border: str = ""
    header_bg: str = ""
    header_text: str = ""
    header_border: str = ""
    footer_bg: str = ""
    footer_text: str = ""
    footer_border: str = ""
    button_bg: str = ""
    button_bg_hover: str = ""
    button_text: str = ""
    button_text_hover: str = ""
    corner_style: str = Field(
        default="soft",
        deprecated=True,
        description="Legacy component style shorthand retained while radius fields remain the canonical component controls.",
    )
    container_width: str = ""
    content_width: str = ""
    card_radius: str = ""
    button_radius: str = ""
    input_radius: str = ""
    seo_title: str = ""
    seo_description: str = ""
    missing_fields: list[str] = Field(default_factory=list)


class OrionSiteSummaryData(BaseModel):
    summary: OrionSiteSummary


SiteDecisionMode = Literal[
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
    "off_topic",
]


class OrionSiteDecisionRequest(BaseModel):
    message: str = ""
    current_draft: OrionSiteSummary | None = None
    card_key: str | None = None
    current_card_draft: dict[str, object] | None = None
    saved_card_values: dict[str, object] | None = None


class OrionSiteDecision(BaseModel):
    mode: SiteDecisionMode = "off_topic"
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


class OrionSiteDecisionData(BaseModel):
    decision: OrionSiteDecision


class OrionSiteProposal(BaseModel):
    site_name: str = ""
    logo_alt_text: str | None = None
    site_name_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.brand in proposal responses.",
    )
    logo_path: str | None = None
    primary_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.primary in proposal responses.",
    )
    nav_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.nav in proposal responses.",
    )
    theme: SiteTheme | None = None
    default_seo_title: str | None = None
    default_seo_description: str | None = None
    agent_notes: str = ""
    apply_mode: Literal["put", "patch"] = "put"
    metadata: dict[str, object] = Field(default_factory=dict)


class OrionSiteProposalData(BaseModel):
    proposal: OrionSiteProposal


class OrionSitePostProposalRequest(BaseModel):
    message: str = ""
    current_summary: OrionSiteSummary | dict[str, object] | None = None
    card_key: str | None = None
    current_card_draft: dict[str, object] | None = None


class OrionSitePostProposalData(BaseModel):
    summary: OrionSiteSummary
    proposal: OrionSiteProposal


class OrionSiteApplyRequest(BaseModel):
    proposal: OrionSiteProposal


SitePatchField = Literal[
    "site_name",
    "short_description",
    "logo_preference",
    "style_words",
    "color_preferences",
    "font_preference",
    "corner_style",
    "seo_title",
    "seo_description",
]


class OrionSitePatchChange(BaseModel):
    field: SitePatchField
    label: str = ""
    current_value: str | list[str] | None = None
    suggested_value: str | list[str] | None = None
    reason: str = ""


class OrionSitePatchProposalRequest(BaseModel):
    message: str = ""
    current_summary: OrionSiteSummary | None = None


class OrionSitePatchProposal(BaseModel):
    """Legacy patch-era proposal shape retained for compatibility with older Orion flows."""

    changes: list[OrionSitePatchChange] = Field(default_factory=list)
    agent_notes: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class OrionSitePatchProposalData(BaseModel):
    patch: OrionSitePatchProposal


class OrionSitePatchApplyRequest(BaseModel):
    patch: OrionSitePatchProposal
