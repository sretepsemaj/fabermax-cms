"""Copying another FaberMax site's look onto the site being imported: colours, fonts, header and logo.

The source site's settings are already FaberMax settings, so they are copied as they are,
through the same validated saves the admin and the look reader use, and the site is set to
use its own look. The logo picture is stored again for the new site; the source site and its
files are only read.
"""
from __future__ import annotations

import copy

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media, Site, SiteConfig
from app.models.header_nav import HeaderNavSettings
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.media import MediaUploadFields
from app.schemas.site_config import SiteConfigUpdate
from app.services.header_nav.commands import replace_header_nav
from app.services.media.images.uploads import process_upload_db
from app.services.site_config.commands import update_site_config
from app.services.site_import.cms_site.reader import SiteMediaFetcher
from app.services.site_import.fetch import ImportFetchError


def copy_look(db: Session, source: Site) -> list[str]:
    """Give the active site the source site's look; lines for the report."""
    config = db.scalar(select(SiteConfig).where(SiteConfig.site_id == source.id))
    theme = copy.deepcopy(config.theme_json) if config and config.theme_json else None
    identity_source = (config.identity_json if config else None) or {}
    identity: dict = {"look": "own"}
    lines = []
    logo_key = identity_source.get("logo_media_key")
    logo = db.scalar(select(Media).where(Media.site_id == source.id, Media.file_key == logo_key,
                                         Media.is_deleted.is_(False))) if logo_key else None
    if logo is not None:
        try:
            raw, content_type = SiteMediaFetcher(db, source).get_file(logo.file_path)
        except ImportFetchError as exc:
            lines.append(f"Logo not copied: {exc}. Upload it under Site settings.")
        else:
            stored = process_upload_db(db, request=MediaUploadFields(
                media_role="site_logo", status="published", title=logo.title, alt_text=logo.alt_text,
                collection=logo.collection, category=logo.category), raw=raw, content_type=content_type)
            identity.update(logo_media_key=stored["file_key"],
                            logo_alt_text=identity_source.get("logo_alt_text") or logo.alt_text or None)
            lines.append("Logo copied.")
    elif logo_key:
        lines.append("Logo not copied: the source site's logo picture is missing. Upload it under Site settings.")
    payload: dict = {"identity": identity, **({"theme": theme} if theme else {})}
    update_site_config(db, SiteConfigUpdate.model_validate(payload), commit=False, normalize_theme=False)
    header = db.scalar(select(HeaderNavSettings).where(HeaderNavSettings.site_id == source.id))
    if header is not None:
        replace_header_nav(db, HeaderNavReplace.model_validate(
            {key: getattr(header, key) for key in HeaderNavReplace.model_fields}), commit=False)
    db.commit()
    copied = ", ".join(part for part, done in (("colours and fonts", theme), ("header", header)) if done)
    return [f"Look copied from {source.slug}: {copied or 'nothing'}; the site uses its own look.", *lines]
