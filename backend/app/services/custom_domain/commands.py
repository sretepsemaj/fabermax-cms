from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.schemas.custom_domain import CustomDomain
from app.services.custom_domain.errors import custom_domain_taken
from app.services.custom_domain.mail import read_mail_servers
from app.services.custom_domain.queries import get_custom_domain
from app.services.export.errors import publish_target_missing
from app.services.export.targets import get_publish_target
from app.services.sites.stage import ensure_may_go_public


def set_custom_domain(db: Session, domain: str) -> CustomDomain:
    """Give the active site's GitHub Pages its own domain.

    The site needs its repository first: the domain is written into that
    repository's CNAME file. A new domain records its mail servers now, before
    any DNS change, so the check can tell if the move touched email. Saving the
    same domain again keeps that first reading.
    """
    ensure_may_go_public(db)
    target = get_publish_target(db)
    if target is None:
        raise publish_target_missing()
    # Across sites on purpose: GitHub serves a domain from one repository only.
    owner = db.execute(
        select(SitePublishTarget.site_id).where(
            SitePublishTarget.custom_domain == domain, SitePublishTarget.site_id != target.site_id
        )
    ).first()
    if owner is not None:
        raise custom_domain_taken(domain)
    if target.custom_domain != domain:
        target.custom_domain = domain
        target.custom_domain_mx_json = read_mail_servers(domain)
    db.commit()
    return get_custom_domain(db)


def clear_custom_domain(db: Session) -> CustomDomain:
    """Back to the github.io address; the next publish leaves the CNAME file alone."""
    target = get_publish_target(db)
    if target is not None:
        target.custom_domain = None
        target.custom_domain_mx_json = None
        db.commit()
    return get_custom_domain(db)
