"""Import-owned, read-only preparation. Reserved identities are persisted unchanged.

No upload or page command runs here: those commands commit and write files. Use
normal upload schemas/decoders and public serializers on unattached model rows.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import (
    ALLOWED_IMAGE_FILE_TYPES,
    MAX_UPLOAD_SIZE_MB,
    MEDIA_URL_PREFIX,
)
from app.models import CmsPage, Media, SiteConfig
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages._serializers import serialize_page_row
from app.services.cms_pages._templates import prepare_create_fields
from app.services.errors import DomainError
from app.services.media._paths import RESERVED_GALLERY_SLUGS
from app.services.media._serializers import row_to_media_public_read, row_to_media_read
from app.services.media._storage import (
    IMAGE_PURPOSE_BY_ROLE,
    SITES_DIR_NAME,
    get_image_media_storage_for_role,
)
from app.services.media._strings import slugify, split_csv
from app.services.media.documents import (
    DOCUMENT_TYPES,
    FILES_DIR_NAME,
    DocumentRefused,
    store_document,
)
from app.services.media.images._processing import open_uploaded_image
from app.services.media.images._staging import stage_webp_image
from app.services.media.images.uploads import new_file_base
from app.services.redirects.import_identity import destinations
from app.services.site_import.apply.descriptions import prepare_descriptions
from app.services.site_import.apply.fresh import _removable
from app.services.site_import.apply.plain_text import rewrite_inline
from app.services.site_import.apply.seo import prepare_seo
from app.services.site_import.apply.specs import ApplySpec, DocumentSpec
from app.services.site_import.apply.text_chunks import TextLimitError, bounded_sections
from app.services.site_import.apply.writer import (
    _download_url,
    earlier_import_images,
    image_fields,
    resolved_page_fields,
)
from app.services.site_import.fetch import DOCUMENT_MAX_BYTES, Fetcher
from app.services.sites.context import active_site
from app.utils.slug import slugify as document_slug


@dataclass
class PreparedImport:
    images: dict[str, tuple[Media, bytes]] = field(default_factory=dict)
    documents: dict[str, tuple[DocumentSpec, bytes, str]] = field(default_factory=dict)
    pages: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Before schema compilation, so ignored imported fields cannot disappear unnoticed.
    expected: dict[str, dict[str, Any]] = field(default_factory=dict)
    snapshot_pages: list[dict[str, Any]] = field(default_factory=list)
    snapshot_media: list[dict[str, Any]] = field(default_factory=list)
    issues: list[dict[str, Any]] = field(default_factory=list)
    removed_media_keys: set[str] = field(default_factory=set)
    seo_defaults: dict[str, str] = field(default_factory=dict)
    seo_summary: str = ""

    def store_image(self, db: Session, key: str) -> dict[str, Any]:
        row, raw = self.images[key]
        file_dir, thumb_dir, _ = get_image_media_storage_for_role(active_site(db).public_id, row.media_role)
        with open_uploaded_image(raw) as image:
            staged = stage_webp_image(image, file_dir / f"{row.file_key}.webp",
                                      thumb_dir / f"{row.file_key}-thumb.webp")
        # Leave the unattached snapshot identity alone; the database assigns the
        # row id. File identities and routes are already final, not regenerated.
        row = Media(**{c.name: getattr(row, c.name) for c in Media.__table__.columns
                       if c.name not in {"id", "created_at", "updated_at"}})
        db.add(row)
        try:
            db.commit()
        except Exception:
            db.rollback()
            staged.discard()
            raise
        staged.finalize()
        db.refresh(row)
        return row_to_media_read(row)

    def store_document(self, db: Session, key: str) -> str:
        document, raw, reserved = self.documents[key]
        actual = store_document(db, raw, name=document.key, extension=document.extension)
        assert actual == reserved
        return actual


def prepare_import(db: Session, spec: ApplySpec, fetcher: Fetcher, *, fresh: bool, replace: bool,
                   site_name: str | None = None) -> PreparedImport:
    prepared = PreparedImport()
    site = active_site(db)
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    identity = cfg.identity_json if cfg else {}
    site_name = site_name or identity.get("site_name") or site.name
    prepare_descriptions(spec, site_name)
    previous = list(db.scalars(select(Media).where(Media.site_id == site.id, Media.is_deleted.is_(False))))
    removed = {m.id for m in earlier_import_images(db, spec)} if replace else set()
    if fresh:
        removed.update(db.scalars(select(Media.id).where(*_removable(site.id))))
    survivors = [m for m in previous if m.id not in removed]
    prepared.removed_media_keys = {m.file_key for m in previous if m.id in removed}
    occupied = {((m.collection or "").lower(), (m.category or "").lower(), m.slug) for m in survivors}
    stored = {}
    prefix = MEDIA_URL_PREFIX.rstrip("/") or "/media"
    for index, media in enumerate(spec.media, 1):
        raw, content_type = fetcher.get_file(_download_url(media.image_url))
        if content_type not in ALLOWED_IMAGE_FILE_TYPES:
            raise HTTPException(400, "Only JPEG, PNG, and WEBP images are supported")
        if len(raw) > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            raise HTTPException(413, f"Max upload size is {MAX_UPLOAD_SIZE_MB}MB")
        request = image_fields(media)
        base = new_file_base(collection=request.collection, category=request.category, title=request.title)
        # Same namespace/case and deleted-item semantics as ensure_unique_slug_db,
        # including reservations earlier in this run and the future replacement set.
        namespace = ((request.collection or "").lower(), (request.category or "").lower())
        slug_base = slugify(request.title or base)
        slug, number = slug_base, 2
        while (*namespace, slug) in occupied or (all(namespace) and slug in RESERVED_GALLERY_SLUGS):
            slug, number = f"{slug_base}-{number}", number + 1
        occupied.add((*namespace, slug))
        purpose = IMAGE_PURPOSE_BY_ROLE.get(request.media_role, "general")
        url = f"{prefix}/{SITES_DIR_NAME}/{site.public_id}/images/{purpose}"
        with open_uploaded_image(raw) as image:
            width, height = image.size
        data = request.model_dump(exclude={"tags", "materials"})
        row = Media(**data, id=-index, site_id=site.id, file_key=base, slug=slug,
                    file_path=f"{url}/webp/{base}.webp", thumb_path=f"{url}/thumbs/{base}-thumb.webp",
                    mime_type="image/webp", file_size=len(raw), width=width, height=height,
                    tags_json=split_csv(request.tags), materials_json=split_csv(request.materials), is_deleted=False)
        prepared.images[media.key] = row, raw
        stored[media.key] = row_to_media_public_read(row)
    documents = {}
    for document in spec.documents:
        raw, _ = fetcher.get_file(document.url, max_bytes=DOCUMENT_MAX_BYTES)
        extension = document.extension.lower().lstrip(".")
        signature = DOCUMENT_TYPES.get(extension)
        if signature is None or not raw.startswith(signature):
            raise DocumentRefused(f"{document.title}: the file is not a .{extension} document")
        name = document_slug(document.key, fallback="document")[:80].strip("-") or "document"
        path = f"{prefix}/{SITES_DIR_NAME}/{site.public_id}/{FILES_DIR_NAME}/{name}.{extension}"
        prepared.documents[document.key] = document, raw, path
        documents[document.key] = path
    existing = {} if fresh else {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    seo, prepared.seo_defaults, prepared.seo_summary = prepare_seo(spec, site_name, existing)
    ids = {p.path: existing[p.path].id if p.path in existing else -i for i, p in enumerate(spec.pages, 1)}
    for page in spec.pages:
        raw_fields = {**resolved_page_fields(page, spec, stored, documents), **seo[page.path]}
        def rejected(address: str, part: str, path: str = page.source_path or page.path) -> None:
            spec.not_moved.append({"page": path, "part": part,
                                   "reason": f"link not moved: {address}"})
        raw_fields["content"] = rewrite_inline(raw_fields["content"], spec.source_url + (page.source_path or page.path),
                                               destinations(spec, stored, documents), rejected,
                                               hosts=spec.source_hosts)
        if page.template in {"content", "contact"}:
            try:
                raw_fields["content"]["sections"] = bounded_sections(raw_fields["content"].get("sections", []))
            except TextLimitError as exc:
                prepared.issues.append({"location": page.path, "message": str(exc),
                                        "details": {"part": "page content", "sectionId": exc.section_id}})
        prepared.expected[page.path] = raw_fields
        try:
            fields = prepare_create_fields(CmsPageCreate.model_validate(raw_fields))
        except (DomainError, ValueError) as exc:
            # Still draw the remaining pages and this raw page if possible. A
            # validation failure is never permission to persist the fallback.
            prepared.issues.append({"location": page.path, "message": f"This page cannot be saved: {exc}",
                                    "details": {"part": "page content"}})
            fields = raw_fields
        prepared.pages[page.path] = fields
        row = CmsPage(**{k: v for k, v in fields.items() if k not in {"content", "nav_parent_id"}},
                      id=ids[page.path], site_id=site.id, content_json=fields["content"],
                      nav_parent_id=ids.get(page.parent_path) if page.parent_path else None)
        prepared.pages[page.path] = {k: v for k, v in fields.items() if k != "nav_parent_id"}
        prepared.snapshot_pages.append(serialize_page_row(row))
    prepared.snapshot_pages.extend(serialize_page_row(p) for path, p in existing.items() if path not in ids)
    prepared.snapshot_media = [row_to_media_public_read(m) for m in survivors if m.status == "published"] + list(stored.values())
    return prepared
