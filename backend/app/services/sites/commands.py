from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Site
from app.services.sites.errors import site_slug_reserved
from app.utils.slug import slugify

# Slugs that would take an address the app itself needs, <slug>.cms.fabermax.com.
RESERVED_SLUGS = frozenset({"www", "api", "admin", "mail", "cms", "app", "static"})
# A slug is one DNS label.
MAX_SLUG_LENGTH = 63
# Room for the "-<n>" that keeps a slug unique.
_SUFFIX_ROOM = 4


def create_site(db: Session, *, name: str, slug: str | None = None) -> Site:
    """Create a site with a unique slug and a fresh public id."""
    base = slugify(slug or name, fallback="site")[: MAX_SLUG_LENGTH - _SUFFIX_ROOM].strip("-")
    if base in RESERVED_SLUGS:
        raise site_slug_reserved(base)
    candidate, n = base, 2
    while db.execute(select(Site.id).where(Site.slug == candidate)).first() is not None:
        candidate, n = f"{base}-{n}", n + 1

    site = Site(public_id=str(uuid.uuid4()), slug=candidate, name=name.strip() or "My Site")
    db.add(site)
    db.commit()
    db.refresh(site)
    return site
