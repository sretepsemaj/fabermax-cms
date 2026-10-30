"""The screenshot check's own site: fixed photos, a collection, two themes far apart.

Nothing on it ever changes but what the check sets, so a difference between
two runs comes from a change to the templates, not from someone's content.
It lives on the development database only; see template-library.md, rule 4.
"""
from __future__ import annotations

import io
from typing import Any

from PIL import Image, ImageDraw
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media, Site
from app.schemas.media import MediaUploadFields
from app.schemas.site_config import SiteConfigUpdate
from app.services.cms_pages.template_gallery import write_template_gallery_db
from app.services.media.images.uploads import process_upload_db
from app.services.site_config.commands import update_site_config
from app.services.sites.context import active_site_id
from app.services.sites.setup import create_new_site

CHECK_SITE_SLUG = "template-check"
LONG_PATH = "/templates-long"
COLLECTION = "work"
_PHOTOS = 12
# Wide, tall and square, as real work comes.
_SIZES = ((1200, 800), (800, 1000), (900, 900))
_COLORS = ("#c8553d", "#588b8b", "#f2d0a4", "#2d3047", "#93b7be", "#e0a458")

_SERIF = 'Georgia, "DejaVu Serif", serif'
_SANS = '"Helvetica Neue", Arial, "DejaVu Sans", sans-serif'
# Two themes at opposite ends: light, calm and airy; dark, bold and compact.
THEMES: dict[str, dict[str, Any]] = {
    "calm": {
        "fonts": {"primary": _SERIF, "brand": _SERIF, "nav": _SERIF},
        "colors": {
            "page": {"bg": "#fbfaf6", "panel": "#f2efe6", "text": "#2b2a26", "text_muted": "#6b675d", "border": "#e2ddd0"},
            "header": {"bg": "#fbfaf6", "text": "#2b2a26", "border": "#e2ddd0"},
            "footer": {"bg": "#f2efe6", "text": "#2b2a26", "border": "#e2ddd0"},
            "button": {"bg": "#5b6b4f", "bg_hover": "#4a583f", "text": "#ffffff", "text_hover": "#ffffff"},
        },
        "radius": {"card": "0.25rem", "button": "999px", "input": "4px"},
        "scale": {"text_size": "standard", "contrast": "subtle", "spacing": "airy", "motion": "subtle"},
    },
    "bold": {
        "fonts": {"primary": _SANS, "brand": _SANS, "nav": _SANS},
        "colors": {
            "page": {"bg": "#14161b", "panel": "#1d2027", "text": "#f3f1ea", "text_muted": "#b4b8c2", "border": "#343844"},
            "header": {"bg": "#14161b", "text": "#f3f1ea", "border": "#343844"},
            "footer": {"bg": "#0d0e12", "text": "#f3f1ea", "border": "#343844"},
            "button": {"bg": "#f2b134", "bg_hover": "#d99a1f", "text": "#14161b", "text_hover": "#14161b"},
        },
        "radius": {"card": "1.25rem", "button": "0.5rem", "input": "8px"},
        "scale": {"text_size": "larger", "contrast": "dramatic", "spacing": "compact", "motion": "subtle"},
    },
}


def ensure_check_site_db(db: Session) -> Site:
    """The check's site, made the first time with its photos; the same site after that."""
    site = db.execute(select(Site).where(Site.slug == CHECK_SITE_SLUG)).scalar_one_or_none()
    return site or create_new_site(db, name="Template Check", slug=CHECK_SITE_SLUG)


def prepare_check_site_db(db: Session, theme: str) -> list[str]:
    """For the active (check) site: its photos, the theme, and both templates pages; returns their paths."""
    _ensure_photos_db(db)
    update_site_config(db, SiteConfigUpdate.model_validate({"theme": THEMES[theme]}))
    return [write_template_gallery_db(db), write_template_gallery_db(db, path=LONG_PATH, long_words=True)]


def sample_photo(number: int) -> bytes:
    """A made-up photo: the same picture for the same number, every time."""
    width, height = _SIZES[number % len(_SIZES)]
    image = Image.new("RGB", (width, height), _COLORS[number % len(_COLORS)])
    draw = ImageDraw.Draw(image)
    accent = _COLORS[(number + 3) % len(_COLORS)]
    draw.ellipse((width * 0.2, height * 0.25, width * 0.6, height * 0.25 + width * 0.4), fill=accent)
    draw.rectangle((width * 0.55, height * 0.55, width * 0.9, height * 0.85), fill=_COLORS[(number + 1) % len(_COLORS)])
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _ensure_photos_db(db: Session) -> None:
    have = db.execute(select(Media.id).where(Media.site_id == active_site_id(db), Media.is_deleted.is_(False))).first()
    if have is not None:
        return
    for number in range(_PHOTOS):
        fields = MediaUploadFields(
            media_role="media_image", status="published", title=f"Sample piece {number + 1}",
            alt_text=f"Sample piece {number + 1}", price=f"${(number + 1) * 40}",
            collection=COLLECTION, category="pieces", sort_order=number,
        )
        process_upload_db(db, request=fields, raw=sample_photo(number), content_type="image/png")


