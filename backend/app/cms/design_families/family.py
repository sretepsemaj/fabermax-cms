"""Code-owned presentation bundles, deliberately excluding site content."""
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.footer import FooterPresentation
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import SiteTheme


class FooterDesign(FooterPresentation):
    model_config = ConfigDict(extra="forbid", frozen=True)


class DesignFamily(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    label: str
    description: str = ""
    version: int = Field(default=1, ge=1)
    header: HeaderNavReplace
    footer: FooterDesign
    theme: SiteTheme
