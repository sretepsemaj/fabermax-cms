from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.orion.shared import DecisionConfidence


AdminHomeDecisionMode = Literal[
    "answer_question",
    "offer_navigation",
    "route",
    "unknown",
]


class OrionAdminHomeDecisionRequest(BaseModel):
    message: str = ""


class OrionAdminHomeStep(BaseModel):
    step: str = ""
    domain_key: str = ""
    page_key: str = ""
    card_key: str = ""
    title: str = ""
    short_description: str = ""
    prompt_summary: str = ""
    route: str = ""
    action_label: str = ""
    assistant_context: dict[str, object] = Field(default_factory=dict)


class OrionAdminHomePageContext(BaseModel):
    page_key: str = "admin_home"
    purpose: str = ""
    welcome_message: str = ""
    allowed_modes: list[AdminHomeDecisionMode] = Field(default_factory=list)
    allowed_behavior: list[str] = Field(default_factory=list)
    not_allowed_behavior: list[str] = Field(default_factory=list)
    steps: list[OrionAdminHomeStep] = Field(default_factory=list)


class OrionAdminHomeContextData(BaseModel):
    context: OrionAdminHomePageContext


class OrionAdminHomeDecision(BaseModel):
    mode: AdminHomeDecisionMode = "unknown"
    target_step_key: str | None = None
    topic: str | None = None
    answer: str | None = None
    offer_navigation: bool = False
    route: str | None = None
    action_label: str | None = None
    reason: str | None = None
    confidence: DecisionConfidence = "low"
    model_status: str = "not_configured"
    model_input: dict[str, object] = Field(default_factory=dict)


class OrionAdminHomeDecisionData(BaseModel):
    decision: OrionAdminHomeDecision
