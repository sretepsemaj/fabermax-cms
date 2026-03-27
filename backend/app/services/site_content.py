from __future__ import annotations

import json
import re
from sqlalchemy.orm import Session

from app.core import cache
from app.core import config
from app.models import SiteSettings


SITE_CONTENT_CACHE_KEY = "content:site"


def default_site() -> dict:
    return {
        "siteName": "My Site",
        "logoPath": "",
        "navItems": [
            {"key": "home", "enabled": True, "label": "Home", "href": "/"},
            {"key": "story", "enabled": True, "label": "Story", "href": "/story"},
            {"key": "photos", "enabled": True, "label": "Photos", "href": "/photos"},
            {"key": "about", "enabled": True, "label": "About", "href": "/about"},
            {"key": "contact", "enabled": True, "label": "Contact", "href": "/contact"},
        ],
    }


def _as_bool(value: object, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    return default


def _as_str(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def _slugify(value: str) -> str:
    text = (value or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return re.sub(r"(^-|-$)", "", text)


def clean_site(data: object) -> dict:
    base = default_site()
    if not isinstance(data, dict):
        return base

    site_name = _as_str(data.get("siteName") or base["siteName"]).strip()
    base["siteName"] = site_name or base["siteName"]
    base["logoPath"] = _as_str(data.get("logoPath") or "").strip()

    items = data.get("navItems")
    if isinstance(items, list):
        cleaned: list[dict] = []
        used_keys: set[str] = set()
        for it in items:
            if not isinstance(it, dict):
                continue
            href = _as_str(it.get("href")).strip()
            if not href:
                continue

            href_lower = href.lower()
            if not (
                href.startswith("/")
                or href.startswith("#")
                or href_lower.startswith("http://")
                or href_lower.startswith("https://")
                or href_lower.startswith("mailto:")
                or href_lower.startswith("tel:")
            ):
                href = f"/{href}"

            raw_key = _as_str(it.get("key")).strip().lower()
            raw_label = _as_str(it.get("label") or "").strip()
            key_source = raw_key or raw_label or href
            key = _slugify(key_source)
            if not key:
                continue

            base_key = key
            suffix = 2
            while key in used_keys:
                key = f"{base_key}-{suffix}"
                suffix += 1
            used_keys.add(key)

            cleaned.append(
                {
                    "key": key,
                    "enabled": _as_bool(it.get("enabled"), True),
                    "label": (raw_label or key).strip() or key,
                    "href": href,
                }
            )

        if cleaned:
            base["navItems"] = cleaned

    return base


def _create_default_site_settings_row(db: Session) -> SiteSettings:
    cleaned = clean_site(default_site())
    row = SiteSettings(
        id=1,
        site_name=str(cleaned["siteName"]),
        logo_media_id=str(cleaned.get("logoPath") or "") or None,
        nav_items_json=json.dumps(cleaned["navItems"], ensure_ascii=False),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def load_site(db: Session, use_cache: bool = True) -> dict:
    if use_cache and config.CONTENT_CACHE_ENABLED:
        cached = cache.get(SITE_CONTENT_CACHE_KEY)
        if isinstance(cached, dict):
            return cached

    row = db.get(SiteSettings, 1)
    if row is None:
        row = _create_default_site_settings_row(db)

    nav_items: object = []
    try:
        nav_items = json.loads(row.nav_items_json or "[]")
    except Exception:
        nav_items = []

    payload = {
        "siteName": row.site_name or "My Site",
        "logoPath": row.logo_media_id or "",
        "navItems": nav_items if isinstance(nav_items, list) else [],
    }

    cleaned = clean_site(payload)
    if use_cache and config.CONTENT_CACHE_ENABLED:
        cache.set(SITE_CONTENT_CACHE_KEY, cleaned, ttl_seconds=config.CONTENT_CACHE_TTL_SECONDS)
    return cleaned


def save_site(db: Session, data: object) -> None:
    cleaned = clean_site(data)

    row = db.get(SiteSettings, 1)
    if row is None:
        row = SiteSettings(id=1)
        db.add(row)

    row.site_name = str(cleaned["siteName"])
    row.logo_media_id = str(cleaned.get("logoPath") or "") or None
    row.nav_items_json = json.dumps(cleaned["navItems"], ensure_ascii=False)

    db.commit()

    cache.delete(SITE_CONTENT_CACHE_KEY)


load_site_db = load_site
save_site_db = save_site
