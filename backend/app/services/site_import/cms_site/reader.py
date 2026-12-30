"""Reading another site in this CMS into an ImportPlan, the same shape a website import gives.

For a site already in FaberMax, drawn the old way, that is to be made again as a new
Picture First site (Wendy's `wendy-foster-creative` into `wendyfostercreative`). The
source site is only read; nothing in it changes.

- Home is "/". Its pictures and words come from its sections' values. One to four
  picture tiles that each lead to a page (Wendy's Series, Writing, Contact, About)
  become Home's doors (DES-HOM-2); its other pictures and words are reported not moved.
- A picture page with picture pages under it (Wendy's /gallery, "Series") is the
  series hub: it links to each series, using the series' first picture.
- A picture page under the hub is a series: its pictures are the source site's
  pictures in the page's collection whose category is the page's last address part,
  in their own order, with their titles, descriptions, sizes and prices.
- A Contact page keeps its email; any other page keeps its headings, words and pictures.
- Only published pages and pictures are read. The menu is the source menu.

Pictures are named by their stored address on the source site (/media/sites/<id>/...);
SiteMediaFetcher hands over the bytes of the source site's own pictures, and nothing
else, so the apply step stores copies as an upload would.
"""
from __future__ import annotations

import re
from html import escape
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media, Site, SiteConfig
from app.schemas.site_import import ImportBlock, ImportLink, ImportPage, ImportPlan
from app.services.media._storage import media_url_to_path
from app.services.site_import.fetch import _MAX_BYTES, ImportFetchError

# Source addresses are never fetched; links between the source site's pages are read against this.
SOURCE_HOST = "https://{slug}.copy.invalid"
_TITLE_KEYS = ("title", "headline", "heading")
_TEXT_KEYS = ("intro", "body", "story", "text", "subtitle", "caption", "description")


class SiteMediaFetcher:
    """Hands over the files of the source site's own pictures, and nothing else."""

    def __init__(self, db: Session, site: Site) -> None:
        rows = db.execute(select(Media.file_path, Media.mime_type).where(
            Media.site_id == site.id, Media.is_deleted.is_(False))).all()
        self.files = {path: mime for path, mime in rows if path}

    def get_text(self, url: str) -> str:
        raise ImportFetchError(f"{url} is not read when copying a site")

    def get_file(self, url: str, *, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]:
        if url not in self.files:
            raise ImportFetchError(f"{url} is not one of the source site's pictures")
        path = media_url_to_path(url)
        if path is None or not Path(path).is_file():
            raise ImportFetchError(f"The file for {url} is missing")
        if path.stat().st_size > max_bytes:
            raise ImportFetchError(f"{url} is larger than {max_bytes // (1024 * 1024)} MB")
        return path.read_bytes(), self.files[url]


def read_cms_site(db: Session, site: Site) -> ImportPlan:
    base = SOURCE_HOST.format(slug=site.slug)
    identity = db.scalar(select(SiteConfig.identity_json).where(SiteConfig.site_id == site.id)) or {}
    plan = ImportPlan(source="cms", source_url=base, site_title=identity.get("site_name") or site.name)
    rows = list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id).order_by(CmsPage.id)))
    by_id = {row.id: row for row in rows}
    children: dict[int, list[CmsPage]] = {}
    for row in rows:
        if row.nav_parent_id in by_id and row.published:
            children.setdefault(row.nav_parent_id, []).append(row)
    for kids in children.values():
        kids.sort(key=_order)
    pictures = list(db.scalars(select(Media).where(
        Media.site_id == site.id, Media.is_deleted.is_(False), Media.status == "published",
        Media.media_role == "media_image").order_by(Media.sort_order, Media.id)))
    for row in sorted(rows, key=lambda row: (row.path != "/", _order(row))):
        if not row.published:
            plan.notes.append(f"Left out {row.path}: it is not published.")
            continue
        page = ImportPage(source_url=base + row.path, path=row.path, title=row.title, kind=_kind(row),
                          seo_title=row.seo_title or "", seo_description=row.seo_description or "")
        content = row.content_json or {}
        if row.template == "media":
            header = content.get("page_header") or {}
            _words(page, header.get("intro"))
            parent = by_id.get(row.nav_parent_id) if row.nav_parent_id else None
            if row.id in children:
                page.kind = "text"
                for kid in children[row.id]:
                    cover = next(iter(_series(pictures, kid, content)), None)
                    if cover is None:
                        plan.notes.append(f"{kid.path} has no published pictures.")
                        continue
                    page.blocks.append(ImportBlock(type="image", image_url=cover.file_path, alt=kid.title,
                                                   href=kid.path, source_id=str(cover.id)))
            else:
                source = content.get("source") or {}
                category = row.path.rstrip("/").rsplit("/", 1)[-1] if parent and parent.template == "media" else None
                for media in _pictures(pictures, source.get("collection"), category):
                    page.blocks.append(_picture(media))
        else:
            for section in content.get("sections") or []:
                values = section.get("content") or {}
                values = values.get("values", values) if isinstance(values, dict) else {}
                _values(page, values, plan)
        if page.kind == "home":
            _doors_or_pictures(page)
        elif any(b.source_data.get("door") for b in page.blocks):
            for block in page.blocks:
                block.source_data.pop("door", None)
        plan.pages.append(page)
    plan.navigation = [ImportLink(text=row.nav_label or row.title, href=row.path)
                       for row in sorted(rows, key=_order)
                       if row.published and row.show_in_nav and row.nav_parent_id is None and row.path != "/"]
    return plan


def _doors_or_pictures(home: ImportPage) -> None:
    """One to four picture tiles on Home become its doors; otherwise all its pictures stay a slideshow."""
    tiles = [block for block in home.blocks if block.source_data.get("door")]
    if not 1 <= len(tiles) <= 4:
        for block in tiles:
            block.source_data.pop("door")


def _order(row: CmsPage) -> tuple[int, int]:
    return (row.nav_order if row.nav_order is not None else 10_000, row.id)


def _kind(row: CmsPage) -> Any:
    if row.path == "/":
        return "home"
    if row.template == "contact":
        return "contact"
    return "gallery" if row.template == "media" else "text"


def _series(pictures: list[Media], kid: CmsPage, hub_content: dict) -> list[Media]:
    source = (kid.content_json or {}).get("source") or hub_content.get("source") or {}
    return _pictures(pictures, source.get("collection"), kid.path.rstrip("/").rsplit("/", 1)[-1])


def _pictures(pictures: list[Media], collection: str | None, category: str | None) -> list[Media]:
    return [m for m in pictures if (collection is None or m.collection == collection)
            and (category is None or m.category == category)]


def _picture(media: Media) -> ImportBlock:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", media.description or "") if part.strip()]
    data: dict[str, Any] = {"title": media.title,
                            "description": "".join(f"<p>{escape(part)}</p>" for part in paragraphs)}
    if media.price:
        data["price"] = media.price
    if media.size:
        data["size"] = media.size
    if media.materials_json:
        data["materials"] = list(media.materials_json)
    return ImportBlock(type="image", image_url=media.file_path, alt=media.alt_text or media.title,
                       source_id=str(media.id), source_data=data)


def _words(page: ImportPage, text: Any) -> None:
    if isinstance(text, str):
        for paragraph in (part.strip() for part in re.split(r"\n+", text)):
            if paragraph:
                page.blocks.append(ImportBlock(type="paragraph", text=paragraph))


def _photo(value: Any) -> dict | None:
    if isinstance(value, dict) and isinstance(value.get("path"), str) and value["path"].strip() \
            and value.get("source", "path") == "path":
        return value
    return None


def _values(page: ImportPage, values: dict, plan: ImportPlan) -> None:
    """One section's headings, then its own picture, then its words and emails.

    A fixed order, not the stored key order: the same section can be stored with
    its words before its picture, and the picture must still go with its words.
    """
    for key in _TITLE_KEYS:
        text = values.get(key)
        if isinstance(text, str) and text.strip() and text.strip().lower() != page.title.strip().lower():
            page.blocks.append(ImportBlock(type="heading", text=text.strip()))
    for value in values.values():
        if photo := _photo(value):
            page.blocks.append(ImportBlock(type="image", image_url=photo["path"], alt=photo.get("alt") or ""))
    for key, value in values.items():
        if key in _TITLE_KEYS or (key == "source" and isinstance(value, str)) or _photo(value):
            continue
        if key == "eyebrow":
            if isinstance(value, str) and value.strip():
                plan.notes.append(f"{page.path}: small line above a heading not moved: {value.strip()}")
        elif key in _TEXT_KEYS:
            _words(page, value)
        elif isinstance(value, dict):
            href = str(value.get("href") or "")
            if href.startswith("mailto:") and href[7:] not in page.emails:
                page.emails.append(href[7:])
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict) and (photo := _photo(item.get("photo"))):
                    link = item.get("link") or {}
                    href, label = str(link.get("href") or ""), str(link.get("label") or "").strip()
                    # A picture tile that leads somewhere: on Home it can be a door (DES-HOM-2).
                    door = {"title": label, "href": href} if label and href else None
                    page.blocks.append(ImportBlock(type="image", image_url=photo["path"], alt=photo.get("alt") or "",
                                                   href=href, source_data={"door": door} if door else {}))
                elif isinstance(item, dict):
                    _values(page, item, plan)
