from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.services.sites.stage import SiteStage


class SiteStageUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    stage: SiteStage


class SiteStageRead(BaseModel):
    slug: str
    stage: str


class DemoLinkCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # The business owner's email: the link signs up this email only.
    email: str = Field(..., min_length=3, max_length=320)


class DemoLinkRead(BaseModel):
    # Opens the site's home page; shown once, since only its hash is stored.
    url: str
    email: str
    expires_at: datetime
