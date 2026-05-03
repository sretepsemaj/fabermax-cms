from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PageTemplateDetail(BaseModel):
    value: str
    label: str
    description: str | None = None
    default_content: dict[str, Any] = Field(default_factory=dict)
