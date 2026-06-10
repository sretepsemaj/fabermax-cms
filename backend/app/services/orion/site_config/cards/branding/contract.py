from __future__ import annotations

from typing import Any


CARD_KEY = "branding"

ALLOWED_FIELDS = [
    "site_name",
    "logo_path",
    "logo_alt_text",
]

ALLOWED_MODES = [
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
]

OUT_OF_SCOPE = {
    "colors": "theme",
    "theme": "theme",
    "body font": "typography",
    "main font": "typography",
    "brand font": "typography",
    "site name font": "typography",
    "nav font": "typography",
    "seo": "seo",
    "search": "seo",
    "search description": "seo",
    "buttons": "components",
    "corner radius": "components",
    "layout": "components",
    "starter pages": "site_profile",
    "media roles": "site_profile",
    "collections": "site_profile",
    "contact details": "contact_page",
}


def card_contract_for_model() -> dict[str, Any]:
    return {
        "card_key": CARD_KEY,
        "title": "Branding",
        "purpose": (
            "Collect the basic brand identity for the site. This card only controls "
            "the site name, an optional existing logo file path, and optional logo alt text."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "field_help": {
            "site_name": "The public name visitors see for the website or brand.",
            "logo_path": (
                "Optional path to a logo file already available to the site, such as "
                "/logo.png. Leave blank if there is no logo yet."
            ),
            "logo_alt_text": (
                "Optional plain-language alt text for the logo image. Leave blank to "
                "let the site use a safe fallback based on the site name."
            ),
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for allowed_fields.",
            "Do not treat fonts, colors, SEO, body font, buttons, starter pages, contact details, or theme style as Branding fields.",
            "If the admin asks about a Branding field or how this card works, use answer_question.",
            "If the admin provides or changes one of the allowed fields, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to change a field handled by another Site Identity & Theme card, use switch_card and set target_card_key when known.",
            "If the admin asks to change a field handled by another Orion domain, use redirect_domain and set target_domain_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "site_name": None,
        "logo_path": None,
        "logo_alt_text": None,
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _branding_topic_from_message(compact, topic)

    if "logo" in compact:
        if "alt" in compact:
            return "logo_alt_text", None, (
                "Logo alt text is the screen-reader description for the logo image. "
                "If you leave it blank, the site can fall back to the site name."
            )
        return "logo_path", None, (
            "A logo path is the file location for a logo already available to the site, "
            "such as /logo.png. If you do not have a logo yet, leave it blank."
        )

    if "font" in compact:
        return resolved_topic, "typography", (
            "Fonts belong to the Typography card. Branding only handles the site name, "
            "optional logo path, and optional logo alt text."
        )

    if "color" in compact or "theme" in compact:
        return resolved_topic, "theme", (
            "Colors belong to the Theme card, not Branding. "
            "This card only handles the site name, optional logo path, and optional logo alt text."
        )

    if "seo" in compact or "search" in compact:
        return resolved_topic, "seo", (
            "Search descriptions belong to a later SEO section, not Branding. "
            "This card only handles the site name, optional logo path, and optional logo alt text."
        )

    if "button" in compact or "corner" in compact:
        return resolved_topic, "components", (
            "Buttons and corners belong to a later component styling section, not Branding. "
            "This card only handles the site name, optional logo path, and optional logo alt text."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Branding controls the public site name, an optional logo file path, "
            "and optional logo alt text."
        )

    if mode in {"switch_card", "redirect_domain"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Branding. This card only handles the site name, "
            "optional logo path, and optional logo alt text."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _branding_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"site name", "site_name", "name", "brand name"}:
        return "site_name"
    if normalized_topic in {"logo", "logo path", "logo_path"}:
        return "logo_path"
    if normalized_topic in {"logo alt text", "logo_alt_text", "alt text", "alt"}:
        return "logo_alt_text"
    if normalized_topic in {"font", "brand font", "site name font", "site_name_font", "nav font"}:
        return "primary_font"

    if "site name" in message or "brand name" in message:
        return "site_name"
    if "logo" in message:
        if "alt" in message:
            return "logo_alt_text"
        return "logo_path"
    if "font" in message:
        return "primary_font"

    return topic
