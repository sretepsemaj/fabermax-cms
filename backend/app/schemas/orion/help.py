"""Help in the admin: a question, and its answer with an optional button."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HelpRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=1_000)
    # The admin screen the question was asked on, such as /admin/pages/12.
    pathname: str = Field("", max_length=300)


class HelpData(BaseModel):
    answer: str
    action_label: str | None = None
    href: str | None = None
    action: Literal["ask_orion", "open"] | None = None
    model_status: str = ""
