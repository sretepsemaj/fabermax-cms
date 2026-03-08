from __future__ import annotations

import json
from sqlalchemy.orm import Session

from api.models import SiteSettings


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
        for it in items:
            if not isinstance(it, dict):
                continue
            key = _as_str(it.get("key")).strip().lower()
            href = _as_str(it.get("href")).strip()
            if not key or not href:
                continue
            cleaned.append(
                {
                    "key": key,
                    "enabled": _as_bool(it.get("enabled"), True),
                    "label": _as_str(it.get("label") or key).strip() or key,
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


def load_site_db(db: Session) -> dict:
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
    return clean_site(payload)


def save_site_db(db: Session, data: object) -> None:
    cleaned = clean_site(data)

    row = db.get(SiteSettings, 1)
    if row is None:
        row = SiteSettings(id=1)
        db.add(row)

    row.site_name = str(cleaned["siteName"])
    row.logo_media_id = str(cleaned.get("logoPath") or "") or None
    row.nav_items_json = json.dumps(cleaned["navItems"], ensure_ascii=False)

    db.commit()
