from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import SITE_BASE_DOMAINS
from app.models import Site, SiteDomain
from app.services.sites.queries import get_default_site


def normalize_host(raw: str) -> str:
    """Lowercase hostname without port or trailing dot; the first one of a forwarded list."""
    host = raw.split(",", 1)[0].strip().lower()
    if host.startswith("["):
        return host.split("]", 1)[0] + "]"
    return host.rsplit(":", 1)[0].rstrip(".") if ":" in host else host.rstrip(".")


def site_slug_for_host(host: str) -> str | None:
    """The <slug> of a <slug>.<base domain> address, or None for any other host."""
    for domain in SITE_BASE_DOMAINS:
        suffix = f".{domain}"
        if host.endswith(suffix):
            label = host[: -len(suffix)]
            if label and "." not in label:
                return label
    return None


def resolve_site_for_host(db: Session, raw_host: str) -> Site | None:
    """The site an address belongs to.

    <slug>.<base domain> names a site by slug and is None when no site has that
    slug. A hostname registered in site_domains names its site. Any other host,
    such as cms.fabermax.com or localhost, gets the default site.
    """
    host = normalize_host(raw_host)
    slug = site_slug_for_host(host)
    if slug is not None:
        return db.execute(select(Site).where(Site.slug == slug)).scalar_one_or_none()

    site_id = db.execute(select(SiteDomain.site_id).where(SiteDomain.hostname == host)).scalar_one_or_none()
    if site_id is not None:
        return db.get(Site, site_id)
    return get_default_site(db)
