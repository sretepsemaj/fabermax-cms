from __future__ import annotations

from pathlib import Path
import os
import json

from fastapi import HTTPException

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
CONTENT_DIR = DATA_DIR / "content"
SITE_PATH = CONTENT_DIR / "site.json"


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


def load_site() -> dict:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    if not SITE_PATH.exists():
        return default_site()

    try:
        data = json.loads(SITE_PATH.read_text(encoding="utf-8"))
    except Exception:
        raise HTTPException(500, "Failed to read site.json")

    return clean_site(data)


def save_site(data: object) -> None:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = clean_site(data)
    SITE_PATH.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")
