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


def site_address(request_host: str, slug: str) -> str:
    """The site's own address, <slug>.<base domain>, under the base domain of the
    address the request came in on, keeping its port.

    From cms.fabermax.com or another site's address it is
    <slug>.cms.fabermax.com; from localhost:3000 it is <slug>.localhost:3000.
    """
    raw = request_host.split(",", 1)[0].strip().lower()
    port = ""
    if not raw.startswith("[") and raw.count(":") == 1:
        raw, port = raw.split(":")
        port = f":{port}"
    host = raw.rstrip(".")
    base = next(
        (domain for domain in SITE_BASE_DOMAINS if host == domain or host.endswith(f".{domain}")),
        SITE_BASE_DOMAINS[0] if SITE_BASE_DOMAINS else host,
    )
    return f"{slug}.{base}{port}"


def is_own_address(db: Session, site: Site, raw_host: str) -> bool:
    """True when the host is the site's own address or one of its registered domains,
    not an address that only falls back to it."""
    host = normalize_host(raw_host)
    if site_slug_for_host(host) == site.slug:
        return True
    return (
        db.execute(
            select(SiteDomain.id).where(SiteDomain.site_id == site.id, SiteDomain.hostname == host)
        ).first()
        is not None
    )


def is_served_address(db: Session, raw_host: str) -> bool:
    """Whether the installation answers on this address: the app's own base
    domain, an existing site's <slug>.<base domain>, or a registered domain.

    The web server asks before it requests an HTTPS certificate, so nobody can
    make it request one for every name under the wildcard DNS record.
    """
    host = normalize_host(raw_host)
    if not host:
        return False
    if host in SITE_BASE_DOMAINS:
        return True
    slug = site_slug_for_host(host)
    if slug is not None:
        return db.execute(select(Site.id).where(Site.slug == slug)).first() is not None
    return db.execute(select(SiteDomain.id).where(SiteDomain.hostname == host)).first() is not None
