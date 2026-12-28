"""Writing an ApplySpec into the active site: images and documents first, then pages.

Everything goes through the same services as the admin, so an imported page
or image is checked exactly like one made by hand. Pages are created or
updated by address; the site's other pages are left alone.

An import into a site that already has one is refused, unless it replaces
the earlier one: then the images that import made are removed first. Those
are the images in the collections this import fills, and the images shown
on the pages at the addresses it writes. Nothing else is touched.
Documents are files named after their link, so a second import writes over
the first one's.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.services.site_import.apply.prepared import PreparedImport

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.schemas.media import MediaUploadFields
from app.schemas.site_config import SiteConfigUpdate
from app.services.cms_pages.commands import build_page_row_db, update_admin_page_db
from app.services.media.commands import delete_admin_media_db
from app.services.media.documents import DocumentRefused, store_document
from app.services.media.images.uploads import process_upload_db
from app.services.menu.operations import group_pages
from app.services.redirects.commands import save_redirects
from app.services.redirects.import_identity import destinations, rewrite_links
from app.services.site_config.commands import update_site_config
from app.services.site_config.style_guide import get_style_guide, set_style_guide
from app.services.site_import.apply.recipe_galleries import with_gallery_routes
from app.services.site_import.apply.specs import (
    ApplySpec,
    DocumentSpec,
    MediaSpec,
    MenuGroupSpec,
    PageSpec,
)
from app.services.site_import.fetch import DOCUMENT_MAX_BYTES, Fetcher, ImportFetchError
from app.services.site_starters.picture_first import home_content
from app.services.sites.context import active_site_id

# Squarespace's image server resizes on request; the site keeps at most 1600px anyway.
_SQUARESPACE_IMAGES = "images.squarespace-cdn.com"
_SQUARESPACE_SIZE = "?format=1500w"


class ImportAlreadyApplied(RuntimeError):
    """The site already has images in a collection the import would fill."""


# Roles of the images placed on pages, as opposed to gallery collections.
_PAGE_IMAGE_ROLES = ("home_image", "content_image", "contact_image")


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


def earlier_import_images(db: Session, spec: ApplySpec) -> list[Media]:
    """Read-only replacement selection, shared with prospective preparation."""
    site_id = active_site_id(db)
    collections = {media.collection for media in spec.media if media.collection}
    paths = {page.path for page in spec.pages}
    shown = set()
    for page in db.execute(select(CmsPage).where(CmsPage.site_id == site_id, CmsPage.path.in_(paths))).scalars():
        shown |= _image_paths(page.content_json)
    rows = db.execute(
        select(Media).where(Media.site_id == site_id, Media.is_deleted.is_(False))
    ).scalars().all()
    return [
        row for row in rows
        if row.collection in collections or (row.media_role in _PAGE_IMAGE_ROLES and row.file_path in shown)
    ]


def remove_earlier_import(db: Session, spec: ApplySpec) -> int:
    """Soft-delete the images an earlier import of the same site made; returns how many."""
    earlier = earlier_import_images(db, spec)
    for row in earlier:
        delete_admin_media_db(db, row.file_key)
    return len(earlier)


def apply_spec(db: Session, spec: ApplySpec, fetcher: Fetcher, *, replace: bool = False,
               prepared: PreparedImport | None = None) -> list[str]:
    """Store the images and write the pages; returns what happened, line by line."""
    existing = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == active_site_id(db)))}
    origins: dict[str, list[str]] = {}
    if not spec.source_url:
        paths = {p.id: p.path for p in existing.values()}
        spec, origins = with_gallery_routes(spec, {
            p.path: (paths[p.nav_parent_id], p.recipe_gallery_origin)
            if replace and p.recipe_gallery_origin and p.template == "media" and p.published and p.nav_parent_id in paths
            else None for p in existing.values()
        })
    report: list[str] = []
    if replace:
        report.append(f"Removed {remove_earlier_import(db, spec)} images from the earlier import.")
    taken = collections_in_use(db, spec)
    if taken:
        raise ImportAlreadyApplied(
            f"The site already has images in {', '.join(taken)}. Import with --replace to swap the earlier import "
            "for this one, or this import would add them twice."
        )
    stored: dict[str, dict[str, Any]] = {}
    for media in spec.media:
        try:
            stored[media.key] = prepared.store_image(db, media.key) if prepared else _store_image(db, media, fetcher)
        except (ImportFetchError, HTTPException) as exc:
            detail = exc.detail if isinstance(exc, HTTPException) else str(exc)
            report.append(f"Image left out: {media.title or media.image_url} ({detail})")
    report.append(f"Stored {len(stored)} of {len(spec.media)} images.")
    documents: dict[str, str] = {}
    for document in spec.documents:
        try:
            documents[document.key] = prepared.store_document(db, document.key) if prepared else _store_document(db, document, fetcher)
        except (ImportFetchError, DocumentRefused) as exc:
            # The link goes on to the old site's copy, which works while the old site lasts.
            documents[document.key] = document.url
            report.append(f"Document left on the old site: {document.title} ({exc})")
    if spec.documents:
        kept = sum(1 for document in spec.documents if documents[document.key] != document.url)
        report.append(f"Stored {kept} of {len(spec.documents)} documents.")
    targets = destinations(spec, stored, documents)
    for page in spec.pages:
        fields = resolved_page_fields(page, spec, stored, documents)
        if prepared:
            fields = prepared.pages[page.path]
        current = existing.get(page.path)
        if current is None:
            current = build_page_row_db(db, CmsPageCreate.model_validate(fields))
            db.add(current)
            report.append(f"Created {page.path} ({page.title})")
        else:
            update_admin_page_db(db, current, CmsPageUpdate.model_validate(fields), commit=False)
            report.append(f"Updated {page.path} ({page.title})")
        # Commit ownership with the write; explicit (non-generated) pages have no marker.
        current.recipe_gallery_origin = origins.get(page.path)
        db.commit()
    if prepared:
        # Import-owned review state is never accepted in ordinary creation inputs.
        written_pages = db.scalars(select(CmsPage).where(
            CmsPage.site_id == active_site_id(db), CmsPage.path.in_(prepared.pages)))
        for written_page in written_pages:
            written_page.seo_unchecked = True
        update_site_config(db, SiteConfigUpdate.model_validate({"seo_defaults": prepared.seo_defaults}))
    if spec.source_url or any(page.parent_path for page in spec.pages):
        # Structural parentage is not menu membership.
        written = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == active_site_id(db)))}
        for page in spec.pages:
            if page.parent_path or spec.source_url:
                parent_id = written[page.parent_path].id if page.parent_path else None
                update_admin_page_db(db, written[page.path], CmsPageUpdate(nav_parent_id=parent_id))
    if spec.source_url:
        redirects = {old: new for old, new in targets.items() if old.startswith("/") and old != new}
        count = save_redirects(db, redirects)
        report.append(f"Old links: {count} old addresses now lead to their new pages.")
    if spec.menu_group is not None:
        report.append(_group_in_menu(db, spec.menu_group))
    if spec.style_guide and not get_style_guide(db).style_guide:
        set_style_guide(db, spec.style_guide)
        report.append("Set the starter's style guide; edit it under Site settings.")
    return report


def _group_in_menu(db: Session, group: MenuGroupSpec) -> str:
    """Put the collection pages under one menu item, the same way the Menu card does."""
    ids = [
        page_id
        for path in group.paths
        if (page_id := db.execute(
            select(CmsPage.id).where(CmsPage.site_id == active_site_id(db), CmsPage.path == path)
        ).scalar_one_or_none()) is not None
    ]
    group_pages(db, ids, group.label, group_path=group.group_path)
    return f"Grouped {len(ids)} collections under '{group.label}' in the menu."


def _download_url(url: str) -> str:
    if _SQUARESPACE_IMAGES in url and "?" not in url:
        return f"{url}{_SQUARESPACE_SIZE}"
    return url


def _store_image(db: Session, media: MediaSpec, fetcher: Fetcher) -> dict[str, Any]:
    raw, content_type = fetcher.get_file(_download_url(media.image_url))
    fields = image_fields(media)
    return process_upload_db(db, request=fields, raw=raw, content_type=content_type)


def image_fields(media: MediaSpec) -> MediaUploadFields:
    return MediaUploadFields(
        media_role=media.media_role,
        status="published",
        title=media.title,
        description=media.description,
        alt_text=media.alt_text,
        price=media.price,
        collection=media.collection,
        category=media.category,
        sort_order=media.sort_order,
        tags=", ".join(media.tags),
        size=media.size,
        materials=", ".join(media.materials),
    )


def _store_document(db: Session, document: DocumentSpec, fetcher: Fetcher) -> str:
    raw, _content_type = fetcher.get_file(document.url, max_bytes=DOCUMENT_MAX_BYTES)
    return store_document(db, raw, name=document.key, extension=document.extension)


def _with_files(value: Any, stored: dict[str, dict[str, Any]], documents: dict[str, str]) -> Any:
    """Section content with each {"media": key} replaced by the stored image, or dropped,
    and each {"document": key, "label": words} by a link to the stored document."""
    if isinstance(value, dict):
        if set(value) == {"document", "label"}:
            return {"label": value["label"], "target_type": "external_url", "page_id": None,
                    "href": documents[value["document"]]}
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
            result[name] = _with_files(item, stored, documents)
        return result
    if isinstance(value, list):
        return [_with_files(item, stored, documents) for item in value]
    return value


def resolved_page_fields(page: PageSpec, spec: ApplySpec, stored: dict[str, dict[str, Any]],
                         documents: dict[str, str]) -> dict[str, Any]:
    fields = _page_fields(page, stored, documents)
    if not spec.source_url and page.template == 'media':
        # Folder/recipe plans express the collection in both a route and a
        # Classic filter. Only the route selects pictures in the new document.
        fields['content'] = {'page_header': fields['content']['page_header']}
    elif not spec.source_url and page.template == 'content' and 'sections' in fields['content']:
        # The page title is already drawn. A recipe's duplicate title-only
        # hero has neither a picture nor a paragraph to render as a section.
        sections = fields['content']['sections']
        fields['content']['sections'] = [s for s in sections if not (
            s['type'] == 'content_hero' and s['content'].get('headline') == page.title
            and not any(v for k, v in s['content'].items() if k != 'headline'))]
    elif not spec.source_url and page.template == 'home':
        # Compose the landing from the same acquired photos, not the legacy
        # recipe's hero/banner layouts. Keep the rest of the plan for review.
        photos = [{'source': 'path', 'path': stored[m.key]['file_path'], 'alt': m.alt_text or m.title or page.title}
                  for m in spec.media if m.key in stored and m.media_role == 'home_image']
        destination = next(((p.title, p.path) for p in spec.pages if p.template == 'media'),
                           next(((p.title, p.path) for p in spec.pages if p.path != '/'), (page.title, '/')))
        fields['content'] = home_content(photos, destination)
    if spec.source_url:
        fields["content"] = rewrite_links(fields["content"], spec.source_url + (page.source_path or page.path),
                                           destinations(spec, stored, documents), spec.source_hosts)
    return fields


def _page_fields(page: PageSpec, stored: dict[str, dict[str, Any]], documents: dict[str, str]) -> dict[str, Any]:
    return {
        "title": page.title,
        "path": page.path,
        "template": page.template,
        "published": True,
        "show_in_nav": page.show_in_nav,
        "nav_label": page.nav_label,
        "nav_order": page.nav_order,
        "content": _with_files(page.content, stored, documents),
    }


def _image_paths(value: Any) -> set[str]:
    """The file addresses of every section image in page content."""
    if isinstance(value, dict):
        found = {value["path"]} if value.get("source") == "path" and isinstance(value.get("path"), str) else set()
        for item in value.values():
            found |= _image_paths(item)
        return found
    if isinstance(value, list):
        return set().union(*(_image_paths(item) for item in value)) if value else set()
    return set()
