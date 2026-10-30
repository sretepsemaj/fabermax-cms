"""Ask Orion in the page editor: what is asked, and the page that comes back."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class PageAskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request: str = Field(min_length=3, max_length=1_000)
    title: str = Field("", max_length=255)
    path: str = Field("", max_length=255)
    # The page's sections as the editor has them now, saved or not.
    sections: list[dict[str, Any]] = Field(default_factory=list, max_length=40)


class PageAskData(BaseModel):
    status: Literal["change", "question", "design", "elsewhere", "refused", "unavailable"]
    sections: list[dict[str, Any]] | None = None
    summary: str = ""
    question: str = ""
    changes: list[str] = Field(default_factory=list)
    link: str | None = None
    link_label: str | None = None
    problems: list[str] = Field(default_factory=list)
    attempts: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    seconds: float = 0.0
