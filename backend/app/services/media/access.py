from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Site
from app.services.auth.admin.queries import get_admin_user_for_session_cookie
from app.services.sites.access import site_role
from app.services.sites.demo_link import demo_link_opens
from app.services.sites.queries import get_default_site


def may_view_site_media(db: Session, site_public_id: str, raw_session_token: str, *, demo_token: str | None = None) -> bool:
    """Whether a request may load a file from this site's media folder.

    Like the site's pages: the default site, FaberMax's own landing pages,
    is open to everyone; any other site's files only to its members,
    operators, and a business opening its demo link (services/sites/demo_link.py).
    Its exported copy carries its own files and needs none of this.
    """
    site = db.execute(select(Site).where(Site.public_id == site_public_id)).scalar_one_or_none()
    if site is None:
        return False
    if site.id == get_default_site(db).id:
        return True
    user = get_admin_user_for_session_cookie(db, raw_token=raw_session_token)
    if user is not None and site_role(db, user, site.id) is not None:
        return True
    return demo_link_opens(db, demo_token, site)
