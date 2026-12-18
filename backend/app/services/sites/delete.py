"""Delete a site for good: its rows, picture files, export folders and deploy key.

Nothing changes unless apply is set; the report lists what would go, so the
operator can check the name, pages, domains and repository first.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.db import Base
from app.models import Site, SiteDomain, SitePublishTarget
from app.services.export.connection import deploy_key_root
from app.services.export.manifest import EXPORT_ROOT
from app.services.media._storage import site_media_root
from app.services.sites.queries import ORIGINAL_SITE_ID


class SiteDeleteError(Exception):
    pass


@dataclass
class SiteDeleteReport:
    name: str
    slug: str
    rows: dict[str, int] = field(default_factory=dict)
    domains: list[str] = field(default_factory=list)
    repository: str | None = None
    folders: list[Path] = field(default_factory=list)
    deleted: bool = False


def _site_tables() -> list:
    """Every table with a site_id pointing at sites, children before parents."""
    return [
        table
        for table in reversed(Base.metadata.sorted_tables)
        if "site_id" in table.c and any(fk.column.table.name == "sites" for fk in table.c.site_id.foreign_keys)
    ]


def delete_site(db: Session, slug: str, *, apply: bool, confirm: str | None = None) -> SiteDeleteReport:
    site = db.scalar(select(Site).where(Site.slug == slug))
    if site is None:
        raise SiteDeleteError(f"No site with slug {slug!r}")
    if site.id == ORIGINAL_SITE_ID:
        raise SiteDeleteError("The installation's first site holds older shared files and cannot be deleted")

    report = SiteDeleteReport(name=site.name, slug=site.slug)
    for table in _site_tables():
        count = db.scalar(select(func.count()).select_from(table).where(table.c.site_id == site.id)) or 0
        if count:
            report.rows[table.name] = count
    report.domains = sorted(db.scalars(select(SiteDomain.hostname).where(SiteDomain.site_id == site.id)))
    target = db.scalar(select(SitePublishTarget).where(SitePublishTarget.site_id == site.id))
    if target is not None:
        report.repository = f"{target.owner}/{target.repo}"
        if target.custom_domain:
            report.domains.append(f"{target.custom_domain} (publish target)")
    candidates = [site_media_root(site.public_id), EXPORT_ROOT / "sites" / site.public_id, deploy_key_root() / "sites" / site.public_id]
    report.folders = [path for path in candidates if path.exists()]

    if not apply:
        return report
    if confirm != site.slug:
        raise SiteDeleteError(f"To delete, repeat the slug: --confirm {site.slug}")

    # Explicit deletes, so SQLite without foreign-key enforcement leaves no orphans.
    for table in _site_tables():
        db.execute(delete(table).where(table.c.site_id == site.id))
    db.delete(site)
    db.commit()
    # Files go only after the rows are gone, so a failed delete leaves the site whole.
    for path in report.folders:
        shutil.rmtree(path)
    report.deleted = True
    return report
