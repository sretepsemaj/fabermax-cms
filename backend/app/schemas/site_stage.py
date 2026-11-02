from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.services.sites.stage import SiteStage


class SiteStageUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    stage: SiteStage


class SiteStageRead(BaseModel):
    slug: str
    stage: str
