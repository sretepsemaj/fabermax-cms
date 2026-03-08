from __future__ import annotations

import json
from sqlalchemy.orm import Session

from api.models import ContactPage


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


def _create_default_contact_page_row(db: Session) -> ContactPage:
    cleaned = clean_contact(default_contact())

    row = ContactPage(
        id=1,
        intro_enabled=bool(cleaned["intro"]["enabled"]),
        intro_value=str(cleaned["intro"]["value"]),
        name_enabled=bool(cleaned["name"]["enabled"]),
        name_label=str(cleaned["name"]["label"]),
        name_value=str(cleaned["name"]["value"]),
        email_enabled=bool(cleaned["email"]["enabled"]),
        email_label=str(cleaned["email"]["label"]),
        email_value=str(cleaned["email"]["value"]),
        phone_enabled=bool(cleaned["phone"]["enabled"]),
        phone_label=str(cleaned["phone"]["label"]),
        phone_display=str(cleaned["phone"]["display"]),
        phone_tel=str(cleaned["phone"]["tel"]),
        address_enabled=bool(cleaned["address"]["enabled"]),
        address_label=str(cleaned["address"]["label"]),
        address_line1=str(cleaned["address"]["line1"]),
        address_line2=str(cleaned["address"]["line2"]),
        address_city=str(cleaned["address"]["city"]),
        address_state=str(cleaned["address"]["state"]),
        address_zip=str(cleaned["address"]["zip"]),
        address_country=str(cleaned["address"]["country"]),
        hours_enabled=bool(cleaned["hours"]["enabled"]),
        hours_label=str(cleaned["hours"]["label"]),
        hours_mon=str(cleaned["hours"]["weekly"]["mon"]),
        hours_tue=str(cleaned["hours"]["weekly"]["tue"]),
        hours_wed=str(cleaned["hours"]["weekly"]["wed"]),
        hours_thu=str(cleaned["hours"]["weekly"]["thu"]),
        hours_fri=str(cleaned["hours"]["weekly"]["fri"]),
        hours_sat=str(cleaned["hours"]["weekly"]["sat"]),
        hours_sun=str(cleaned["hours"]["weekly"]["sun"]),
        social_links_json=json.dumps(cleaned["socialLinks"], ensure_ascii=False),
        show_map_link=bool(cleaned["options"]["showMapLink"]),
        show_contact_form=bool(cleaned["options"]["showContactForm"]),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def load_contact_db(db: Session) -> dict:
    row = db.get(ContactPage, 1)
    if row is None:
        row = _create_default_contact_page_row(db)

    social_links: object = []
    try:
        social_links = json.loads(row.social_links_json or "[]")
    except Exception:
        social_links = []

    payload = {
        "intro": {"enabled": bool(row.intro_enabled), "value": row.intro_value or ""},
        "name": {
            "enabled": bool(row.name_enabled),
            "label": row.name_label or "Business",
            "value": row.name_value or "",
        },
        "email": {
            "enabled": bool(row.email_enabled),
            "label": row.email_label or "Email",
            "value": row.email_value or "",
        },
        "phone": {
            "enabled": bool(row.phone_enabled),
            "label": row.phone_label or "Phone",
            "display": row.phone_display or "",
            "tel": row.phone_tel or "",
        },
        "address": {
            "enabled": bool(row.address_enabled),
            "label": row.address_label or "Address",
            "line1": row.address_line1 or "",
            "line2": row.address_line2 or "",
            "city": row.address_city or "",
            "state": row.address_state or "",
            "zip": row.address_zip or "",
            "country": row.address_country or "",
        },
        "hours": {
            "enabled": bool(row.hours_enabled),
            "label": row.hours_label or "Hours",
            "weekly": {
                "mon": row.hours_mon or "",
                "tue": row.hours_tue or "",
                "wed": row.hours_wed or "",
                "thu": row.hours_thu or "",
                "fri": row.hours_fri or "",
                "sat": row.hours_sat or "",
                "sun": row.hours_sun or "",
            },
        },
        "socialLinks": social_links if isinstance(social_links, list) else [],
        "options": {
            "showMapLink": bool(row.show_map_link),
            "showContactForm": bool(row.show_contact_form),
        },
    }
    return clean_contact(payload)


def save_contact_db(db: Session, data: object) -> None:
    cleaned = clean_contact(data)

    row = db.get(ContactPage, 1)
    if row is None:
        row = ContactPage(id=1)
        db.add(row)

    row.intro_enabled = bool(cleaned["intro"]["enabled"])
    row.intro_value = str(cleaned["intro"]["value"])

    row.name_enabled = bool(cleaned["name"]["enabled"])
    row.name_label = str(cleaned["name"]["label"])
    row.name_value = str(cleaned["name"]["value"])

    row.email_enabled = bool(cleaned["email"]["enabled"])
    row.email_label = str(cleaned["email"]["label"])
    row.email_value = str(cleaned["email"]["value"])

    row.phone_enabled = bool(cleaned["phone"]["enabled"])
    row.phone_label = str(cleaned["phone"]["label"])
    row.phone_display = str(cleaned["phone"]["display"])
    row.phone_tel = str(cleaned["phone"]["tel"])

    row.address_enabled = bool(cleaned["address"]["enabled"])
    row.address_label = str(cleaned["address"]["label"])
    row.address_line1 = str(cleaned["address"]["line1"])
    row.address_line2 = str(cleaned["address"]["line2"])
    row.address_city = str(cleaned["address"]["city"])
    row.address_state = str(cleaned["address"]["state"])
    row.address_zip = str(cleaned["address"]["zip"])
    row.address_country = str(cleaned["address"]["country"])

    row.hours_enabled = bool(cleaned["hours"]["enabled"])
    row.hours_label = str(cleaned["hours"]["label"])
    row.hours_mon = str(cleaned["hours"]["weekly"]["mon"])
    row.hours_tue = str(cleaned["hours"]["weekly"]["tue"])
    row.hours_wed = str(cleaned["hours"]["weekly"]["wed"])
    row.hours_thu = str(cleaned["hours"]["weekly"]["thu"])
    row.hours_fri = str(cleaned["hours"]["weekly"]["fri"])
    row.hours_sat = str(cleaned["hours"]["weekly"]["sat"])
    row.hours_sun = str(cleaned["hours"]["weekly"]["sun"])

    row.social_links_json = json.dumps(cleaned["socialLinks"], ensure_ascii=False)
    row.show_map_link = bool(cleaned["options"]["showMapLink"])
    row.show_contact_form = bool(cleaned["options"]["showContactForm"])

    db.commit()
