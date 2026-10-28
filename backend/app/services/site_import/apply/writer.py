"""Writing an ApplySpec into the active site: images first, then pages.

Everything goes through the same services as the admin, so an imported page
or image is checked exactly like one made by hand. Pages are created or
updated by address; the site's other pages are left alone.
"""
from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.schemas.media import MediaUploadFields
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.media.images.uploads import process_upload_db
from app.services.site_import.apply.specs import ApplySpec, MediaSpec, PageSpec
from app.services.site_import.fetch import Fetcher, ImportFetchError
from app.services.sites.context import active_site_id

# Squarespace's image server resizes on request; the site keeps at most 1600px anyway.
_SQUARESPACE_IMAGES = "images.squarespace-cdn.com"
_SQUARESPACE_SIZE = "?format=1500w"


class ImportAlreadyApplied(RuntimeError):
    """The site already has images in a collection the import would fill."""


def collections_in_use(db: Session, spec: ApplySpec) -> list[str]:
    wanted = {media.collection for media in spec.media if media.collection}
    if not wanted:
        return []
    rows = db.execute(
        select(Media.collection).where(
            Media.site_id == active_site_id(db), Media.collection.in_(wanted), Media.is_deleted.is_(False)
        ).distinct()
    ).scalars()
    return sorted(collection for collection in rows if collection)


def apply_spec(db: Session, spec: ApplySpec, fetcher: Fetcher) -> list[str]:
    """Store the images and write the pages; returns what happened, line by line."""
    taken = collections_in_use(db, spec)
    if taken:
        raise ImportAlreadyApplied(
            f"The site already has images in {', '.join(taken)}. Delete them first, or this import would add them twice."
        )
    report: list[str] = []
    stored: dict[str, dict[str, Any]] = {}
    for media in spec.media:
        try:
            stored[media.key] = _store_image(db, media, fetcher)
        except (ImportFetchError, HTTPException) as exc:
            detail = exc.detail if isinstance(exc, HTTPException) else str(exc)
            report.append(f"Image left out: {media.title or media.image_url} ({detail})")
    report.append(f"Stored {len(stored)} of {len(spec.media)} images.")
    existing = {page.path: page for page in db.execute(select(CmsPage).where(CmsPage.site_id == active_site_id(db))).scalars()}
    for page in spec.pages:
        fields = _page_fields(page, stored)
        current = existing.get(page.path)
        if current is None:
            create_admin_page_db(db, CmsPageCreate.model_validate(fields))
            report.append(f"Created {page.path} ({page.title})")
        else:
            update_admin_page_db(db, current, CmsPageUpdate.model_validate(fields))
            report.append(f"Updated {page.path} ({page.title})")
    return report


def _download_url(url: str) -> str:
    if _SQUARESPACE_IMAGES in url and "?" not in url:
        return f"{url}{_SQUARESPACE_SIZE}"
    return url


def _store_image(db: Session, media: MediaSpec, fetcher: Fetcher) -> dict[str, Any]:
    raw, content_type = fetcher.get_file(_download_url(media.image_url))
    fields = MediaUploadFields(
        media_role=media.media_role,
        status="published",
        title=media.title,
        description=media.description,
        alt_text=media.alt_text,
        price=media.price,
        collection=media.collection,
        sort_order=media.sort_order,
        tags=", ".join(media.tags),
    )
    return process_upload_db(db, request=fields, raw=raw, content_type=content_type)


def _with_images(value: Any, stored: dict[str, dict[str, Any]]) -> Any:
    """Section content with each {"media": key} replaced by the stored image, or dropped."""
    if isinstance(value, dict):
        result = {}
        for name, item in value.items():
            if isinstance(item, dict) and set(item) == {"media"}:
                image = stored.get(item["media"])
                if image is not None:
                    result[name] = {
                        "source": "path",
                        "path": image["file_path"],
                        "thumb_path": image.get("thumb_path") or "",
                        "alt": image.get("alt_text") or "",
                        "shape": "natural",
                    }
                continue
            result[name] = _with_images(item, stored)
        return result
    if isinstance(value, list):
        return [_with_images(item, stored) for item in value]
    return value


def _page_fields(page: PageSpec, stored: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return {
        "title": page.title,
        "path": page.path,
        "template": page.template,
        "published": True,
        "show_in_nav": True,
        "nav_label": page.nav_label,
        "nav_order": page.nav_order,
        "content": _with_images(page.content, stored),
    }
