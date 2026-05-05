from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class PageTemplateFieldOption(BaseModel):
    value: str
    label: str
    ui: str | None = None


class PageTemplateField(BaseModel):
    name: str
    label: str
    input: Literal["text", "textarea", "email", "select"]
    description: str | None = None
    default: str | None = None
    placeholder: str | None = None
    rows: int | None = None
    options: list[PageTemplateFieldOption] = Field(default_factory=list)
    ui: str | None = None


class PageTemplateDetail(BaseModel):
    value: str
    label: str
    description: str | None = None
    structured_fields: list[PageTemplateField] = Field(default_factory=list)

