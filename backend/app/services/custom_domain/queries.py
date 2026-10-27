from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.schemas.custom_domain import CustomDomain
from app.services.export.targets import get_publish_target


def pages_host(target: SitePublishTarget) -> str:
    """The GitHub Pages name of the repository's owner, which DNS records point to."""
    return f"{target.owner.lower()}.github.io"


def get_custom_domain(db: Session) -> CustomDomain:
    """The active site's domain; empty until the site has a GitHub repository and a domain."""
    target = get_publish_target(db)
    if target is None:
        return CustomDomain()
    return CustomDomain(
        domain=target.custom_domain,
        github_pages_host=pages_host(target),
        mail_records=target.custom_domain_mx_json,
    )
