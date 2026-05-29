from __future__ import annotations

from pydantic import BaseModel, Field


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
