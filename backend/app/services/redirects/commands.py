from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SiteRedirect
from app.services.sites.context import active_site_id


def save_redirects(db: Session, redirects: dict[str, str]) -> int:
    """Keep the active site's redirects; an old address already listed points at its new page."""
    site_id = active_site_id(db)
    existing = {
        row.from_path: row
        for row in db.execute(select(SiteRedirect).where(SiteRedirect.site_id == site_id)).scalars()
    }
    for from_path, to_path in redirects.items():
        row = existing.get(from_path)
        if row is None:
            db.add(SiteRedirect(site_id=site_id, from_path=from_path, to_path=to_path))
        else:
            row.to_path = to_path
    db.commit()
    return len(redirects)


def list_redirects(db: Session) -> list[dict[str, str]]:
    rows = db.execute(
        select(SiteRedirect).where(SiteRedirect.site_id == active_site_id(db)).order_by(SiteRedirect.from_path)
    ).scalars()
    return [{"from_path": row.from_path, "to_path": row.to_path} for row in rows]
