from __future__ import annotations

from pydantic import BaseModel

from app.schemas.cms_pages import CmsPageRead
from app.schemas.footer import FooterRead
from app.schemas.header_nav import HeaderNavRead
from app.schemas.site_config import SiteConfigRead


class AppLookRead(BaseModel):
    """The FaberMax site's public look, for the app's own screens (DES-APP-1, DES-APP-2).

    Everything here is already public on the FaberMax site's address: its saved
    settings, header, footer and published pages.
    """

    site_config: SiteConfigRead
    header_nav: HeaderNavRead
    footer: FooterRead
    pages: list[CmsPageRead]
