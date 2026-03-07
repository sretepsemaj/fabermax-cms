from __future__ import annotations

from pathlib import Path
import os
import json

from fastapi import HTTPException

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
CONTENT_DIR = DATA_DIR / "content"
CONTACT_PATH = CONTENT_DIR / "contact.json"


def default_contact() -> dict:
    return {
        "intro": {"enabled": False, "value": ""},
        "name": {"enabled": True, "label": "Business", "value": ""},
        "email": {"enabled": True, "label": "Email", "value": ""},
        "phone": {"enabled": False, "label": "Phone", "display": "", "tel": ""},
        "address": {
            "enabled": False,
            "label": "Address",
            "line1": "",
            "line2": "",
            "city": "",
            "state": "",
            "zip": "",
            "country": "",
        },
        "hours": {
            "enabled": False,
            "label": "Hours",
            "weekly": {
                "mon": "",
                "tue": "",
                "wed": "",
                "thu": "",
                "fri": "",
                "sat": "",
                "sun": "",
            },
        },
        "socialLinks": [
            {"enabled": True, "platform": "instagram", "label": "Instagram", "url": ""}
        ],
        "options": {"showMapLink": False, "showContactForm": False},
    }


def _as_bool(value: object, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    return default


def _as_str(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def _clean_toggle_value(data: object, default_enabled: bool, default_value: str, default_label: str | None = None) -> dict:
    enabled = default_enabled
    value = default_value
    label = default_label

    if isinstance(data, dict):
        enabled = _as_bool(data.get("enabled"), default_enabled)
        value = _as_str(data.get("value"))
        if default_label is not None:
            label = _as_str(data.get("label") or default_label)

    out = {"enabled": enabled, "value": value}
    if default_label is not None:
        out["label"] = label or default_label
    return out


def clean_contact(data: object) -> dict:
    base = default_contact()

    if not isinstance(data, dict):
        return base

    intro = data.get("intro")
    if isinstance(intro, dict):
        base["intro"]["enabled"] = _as_bool(intro.get("enabled"), base["intro"]["enabled"])
        base["intro"]["value"] = _as_str(intro.get("value"))

    name = data.get("name")
    if isinstance(name, dict):
        base["name"]["enabled"] = _as_bool(name.get("enabled"), base["name"]["enabled"])
        base["name"]["label"] = _as_str(name.get("label") or base["name"]["label"])
        base["name"]["value"] = _as_str(name.get("value"))

    email = data.get("email")
    if isinstance(email, dict):
        base["email"]["enabled"] = _as_bool(email.get("enabled"), base["email"]["enabled"])
        base["email"]["label"] = _as_str(email.get("label") or base["email"]["label"])
        base["email"]["value"] = _as_str(email.get("value"))

    phone = data.get("phone")
    if isinstance(phone, dict):
        base["phone"]["enabled"] = _as_bool(phone.get("enabled"), base["phone"]["enabled"])
        base["phone"]["label"] = _as_str(phone.get("label") or base["phone"]["label"])
        base["phone"]["display"] = _as_str(phone.get("display"))
        base["phone"]["tel"] = _as_str(phone.get("tel"))

    address = data.get("address")
    if isinstance(address, dict):
        base["address"]["enabled"] = _as_bool(address.get("enabled"), base["address"]["enabled"])
        base["address"]["label"] = _as_str(address.get("label") or base["address"]["label"])
        for k in ("line1", "line2", "city", "state", "zip", "country"):
            base["address"][k] = _as_str(address.get(k))

    hours = data.get("hours")
    if isinstance(hours, dict):
        base["hours"]["enabled"] = _as_bool(hours.get("enabled"), base["hours"]["enabled"])
        base["hours"]["label"] = _as_str(hours.get("label") or base["hours"]["label"])
        weekly = hours.get("weekly")
        if isinstance(weekly, dict):
            for k in ("mon", "tue", "wed", "thu", "fri", "sat", "sun"):
                base["hours"]["weekly"][k] = _as_str(weekly.get(k))

    social_links = data.get("socialLinks")
    cleaned_links: list[dict] = []
    if isinstance(social_links, list):
        for item in social_links:
            if not isinstance(item, dict):
                continue
            cleaned_links.append(
                {
                    "enabled": _as_bool(item.get("enabled"), True),
                    "platform": _as_str(item.get("platform")),
                    "label": _as_str(item.get("label")),
                    "url": _as_str(item.get("url")),
                }
            )

    if cleaned_links:
        base["socialLinks"] = cleaned_links

    options = data.get("options")
    if isinstance(options, dict):
        base["options"]["showMapLink"] = _as_bool(
            options.get("showMapLink"), base["options"]["showMapLink"]
        )
        base["options"]["showContactForm"] = _as_bool(
            options.get("showContactForm"), base["options"]["showContactForm"]
        )

    return base


def load_contact() -> dict:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    if not CONTACT_PATH.exists():
        return default_contact()

    try:
        data = json.loads(CONTACT_PATH.read_text(encoding="utf-8"))
    except Exception:
        raise HTTPException(500, "Failed to read contact.json")

    return clean_contact(data)


def save_contact(data: object) -> None:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = clean_contact(data)

    CONTACT_PATH.write_text(
        json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8"
    )
