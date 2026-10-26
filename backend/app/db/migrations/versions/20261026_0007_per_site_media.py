"""per-site media folders

Revision ID: 0007
Revises: 0006
Create Date: 2026-10-26

Tenancy plan Phase 4b: media moves from <media>/images/... into
<media>/sites/<public_id>/images/..., and stored URLs from
<prefix>/images/... to <prefix>/sites/<public_id>/images/....

Media from before this revision belongs to site 1, the only site that
existed. The upgrade copies those files into site 1's folder, checking each
copy's size, then rewrites the stored URLs in media rows, page content and
site config identity. The old files are left in place, so a failure leaves
nothing broken and the downgrade only has to point URLs back. Old URLs keep
working through app/api/static_media.py.

Downgrade copies any file that exists only in the new folder (an upload made
after the upgrade) back to the old place, then rewrites the URLs back.
A database without site 1 or without old media is left as it is.
"""

from __future__ import annotations

import logging
import shutil
from collections.abc import Sequence
from pathlib import Path

import sqlalchemy as sa
from alembic import op

from app.core.config import MEDIA_DIR, MEDIA_URL_PREFIX

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

logger = logging.getLogger("alembic.runtime.migration")

ORIGINAL_SITE_ID = 1
LEGACY_DIR = "images"
# Columns that store media URLs, as plain text or inside JSON text.
URL_COLUMNS = (
    ("media", "file_path"),
    ("media", "thumb_path"),
    ("cms_pages", "content_json"),
    ("site_config_settings", "identity_json"),
)


def _original_site_public_id(conn: sa.Connection) -> str | None:
    return conn.execute(
        sa.text("select public_id from sites where id = :id"), {"id": ORIGINAL_SITE_ID}
    ).scalar()


def _prefix() -> str:
    return MEDIA_URL_PREFIX.rstrip("/") or "/media"


def _copy_tree(source: Path, target: Path, *, only_missing: bool) -> int:
    copied = 0
    for file in sorted(p for p in source.rglob("*") if p.is_file()):
        destination = target / file.relative_to(source)
        if only_missing and destination.exists():
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, destination)
        if destination.stat().st_size != file.stat().st_size:
            raise RuntimeError(f"Copy of {file} to {destination} is incomplete")
        copied += 1
    return copied


def _rewrite_urls(conn: sa.Connection, old: str, new: str) -> None:
    for table, column in URL_COLUMNS:
        result = conn.execute(
            sa.text(f'update "{table}" set "{column}" = replace("{column}", :old, :new) where "{column}" like :pattern'),
            {"old": old, "new": new, "pattern": f"%{old}%"},
        )
        logger.info("Rewrote media URLs in %s.%s: %s rows", table, column, result.rowcount)


def upgrade() -> None:
    conn = op.get_bind()
    public_id = _original_site_public_id(conn)
    legacy_root = MEDIA_DIR / LEGACY_DIR
    if public_id is None:
        return

    if legacy_root.is_dir():
        copied = _copy_tree(legacy_root, MEDIA_DIR / "sites" / public_id / LEGACY_DIR, only_missing=False)
        logger.info("Copied %s media files into site %s's folder; the originals stay in place", copied, public_id)
    _rewrite_urls(conn, f"{_prefix()}/{LEGACY_DIR}/", f"{_prefix()}/sites/{public_id}/{LEGACY_DIR}/")


def downgrade() -> None:
    conn = op.get_bind()
    public_id = _original_site_public_id(conn)
    if public_id is None:
        return

    site_root = MEDIA_DIR / "sites" / public_id / LEGACY_DIR
    if site_root.is_dir():
        copied = _copy_tree(site_root, MEDIA_DIR / LEGACY_DIR, only_missing=True)
        logger.info("Copied %s media files made after the upgrade back to the old folder", copied)
    _rewrite_urls(conn, f"{_prefix()}/sites/{public_id}/{LEGACY_DIR}/", f"{_prefix()}/{LEGACY_DIR}/")
