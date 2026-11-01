"""Strict operator-authored changes. Original source remains in capture.json."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ProposalValue(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LeadSection(ProposalValue):
    layout: str
    variant: str
    values: dict[str, Any]
    source_refs: list[str] = Field(default_factory=list)


class PageEdit(ProposalValue):
    title: str | None = Field(default=None, max_length=300)
    seo_title: str | None = Field(default=None, max_length=200)
    seo_description: str | None = Field(default=None, max_length=300)
    intro: str | None = Field(default=None, max_length=300)
    hero_image: str | None = None
    hero_alt: str | None = Field(default=None, max_length=300)
    evidence: list[str] = Field(default_factory=list)
    render_source_body: bool = True
    render_source_images: bool = True
    render_source_links: bool = True
    index_paths: list[str] = Field(default_factory=list)
    corrections: dict[str, str] = Field(default_factory=dict)
    lead_sections: list[LeadSection] = Field(default_factory=list)


class MenuEntry(ProposalValue):
    path: str
    label: str
    parent: str | None = None


class Proposal(ProposalValue):
    site_name: str = Field(min_length=1, max_length=200)
    family_key: str = "trade_editorial"
    navigation: list[MenuEntry] = Field(default_factory=list)
    pages: dict[str, PageEdit] = Field(default_factory=dict)
