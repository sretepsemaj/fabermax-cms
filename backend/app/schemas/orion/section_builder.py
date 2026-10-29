"""The section builder in the admin: what is asked, and the section that comes back."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class SectionBuildCurrent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str = Field("", max_length=20_000)
    css: str = Field("", max_length=8_000)
    values: dict[str, Any] = Field(default_factory=dict)


class SectionBuildRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request: str = Field(min_length=3, max_length=1_000)
    copy_text: str = Field("", max_length=8_000)
    image_paths: list[str] = Field(default_factory=list, max_length=12)
    # The section being changed; omitted for a new one.
    current: SectionBuildCurrent | None = None


class SectionBuildData(BaseModel):
    status: Literal["built", "refused", "unavailable"]
    section: dict[str, Any] | None = None
    description: str = ""
    tags: list[str] = Field(default_factory=list)
    notes: str = ""
    problems: list[str] = Field(default_factory=list)
    attempts: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    seconds: float = 0.0
