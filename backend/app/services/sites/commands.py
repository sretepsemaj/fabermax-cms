from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Site
from app.utils.slug import slugify


def create_site(db: Session, *, name: str, slug: str | None = None) -> Site:
    """Create a site with a unique slug and a fresh public id."""
    base = slugify(slug or name, fallback="site")
    candidate, n = base, 2
    while db.execute(select(Site.id).where(Site.slug == candidate)).first() is not None:
        candidate, n = f"{base}-{n}", n + 1

    site = Site(public_id=str(uuid.uuid4()), slug=candidate, name=name.strip() or "My Site")
    db.add(site)
    db.commit()
    db.refresh(site)
    return site
