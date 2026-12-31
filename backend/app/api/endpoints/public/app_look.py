from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.errors import ApiException
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.app_look import AppLookRead
from app.schemas.cms_pages import CmsPageRead
from app.services.cms_pages.queries import list_public_pages_db
from app.services.footer.queries import get_footer
from app.services.header_nav.queries import get_header_nav
from app.services.site_config.queries import get_site_config
from app.services.sites.context import use_site
from app.services.sites.queries import find_default_site

router = APIRouter()

RESOURCE = "public.app_look"


@router.get("", response_model=ApiResponse[AppLookRead], name="public.app_look:get")
def get_app_look(db: Session = Depends(get_db)) -> ApiResponse[AppLookRead]:
    """The FaberMax site's look, whichever address asks.

    Login, signup and the admin wear the default site's (CMS_DEFAULT_SITE) look
    on every address, so this route does not follow the address's site, and no
    other site's settings can change it. @clause DES-APP-1, DES-APP-2
    """
    try:
        site = find_default_site(db)
    except LookupError:
        site = None
    if site is None:
        raise ApiException(
            status_code=status.HTTP_404_NOT_FOUND,
            resource=RESOURCE,
            action="get",
            code="APP_LOOK_NOT_FOUND",
            message="FaberMax's site is not set up",
        )
    with use_site(site.id):
        look = AppLookRead(
            site_config=get_site_config(db),
            header_nav=get_header_nav(db),
            footer=get_footer(db),
            pages=[
                CmsPageRead.model_validate(page) for page in list_public_pages_db(db)
            ],
        )
    return ApiResponse(
        ok=True, data=look, meta=ApiMeta(resource=RESOURCE, action="get"), error=None
    )
