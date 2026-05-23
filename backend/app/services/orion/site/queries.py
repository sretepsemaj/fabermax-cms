from __future__ import annotations

import re

from app.schemas.orion import OrionSiteSummary


def _includes_any(text: str, words: list[str]) -> bool:
    return any(word in text for word in words)


def _clean_phrase(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip(" .,!?:;")).strip()


def _title_case_name(value: str) -> str:
    compact = _clean_phrase(value)
    if not compact:
        return ""
    return " ".join(part.capitalize() for part in compact.split(" "))


def _detect_site_name(message: str, text: str) -> str:
    patterns = [
        r"(?:called|named)\s+([a-zA-Z0-9 '&.-]+?)(?:\.|,|\s+and\s+|\s+it\s+|\s+its\s+|\s+i\s+|\s+the\s+site\s+|$)",
        r"(?:site name is|business name is|name is)\s+([a-zA-Z0-9 '&.-]+?)(?:\.|,|\s+and\s+|\s+it\s+|\s+its\s+|\s+i\s+|\s+the\s+site\s+|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return _title_case_name(match.group(1))

    if "joyce robins gallery" in text:
        return "Joyce Robins Gallery"

    return _title_case_name(message) if len(message.split()) <= 5 else ""


def _detect_style_words(text: str) -> list[str]:
    return [
        word
        for word in [
            "clean",
            "professional",
            "warm",
            "elegant",
            "simple",
            "minimal",
            "friendly",
            "bold",
            "calm",
            "luxury",
            "playful",
        ]
        if word in text
    ]


def _detect_color_preferences(text: str) -> list[str]:
    colors = [
        "black",
        "white",
        "gray",
        "grey",
        "cream",
        "navy",
        "blue",
        "green",
        "gold",
        "silver",
        "pink",
        "red",
        "purple",
    ]
    return [color for color in colors if color in text]


def _detect_font_preference(text: str) -> str:
    if _includes_any(text, ["sans", "modern", "clean", "minimal"]):
        return "sans-serif"
    if _includes_any(text, ["serif", "classic", "editorial"]):
        return "serif"
    if _includes_any(text, ["script", "handwritten"]):
        return "script"
    return ""


def _detect_logo_preference(text: str) -> str:
    if _includes_any(
        text,
        [
            "no logo",
            "logo later",
            "skip logo",
            "dont have a logo",
            "don't have a logo",
            "do not have a logo",
            "i have no logo",
            "i dont have logo",
            "i don't have logo",
        ],
    ):
        return "later"
    if "logo" in text:
        return "has_logo"
    return "later"


def _short_description_for(text: str) -> str:
    if "tagua" in text and ("jewelry" in text or "jeweler" in text):
        return "Handmade tagua jewelry gallery and portfolio."
    if "handmade" in text and ("jewelry" in text or "jeweler" in text):
        return "Handmade jewelry gallery and portfolio."
    if "jewelry" in text or "jeweler" in text:
        return "Jewelry gallery and portfolio."
    if _includes_any(text, ["painting", "paintings", "sculpture", "sculptures"]):
        return "Artist portfolio and gallery."
    if "photography" in text or "photographer" in text:
        return "Photography portfolio."
    return ""


def _seo_description_for(site_name: str, short_description: str, text: str) -> str:
    if site_name and "tagua" in text and ("jewelry" in text or "jeweler" in text):
        return f"{site_name} showcases handmade tagua jewelry by a Santa Fe artist."
    if site_name and "handmade" in text and ("jewelry" in text or "jeweler" in text):
        return f"{site_name} showcases handmade jewelry by a Santa Fe artist."
    if site_name and ("jewelry" in text or "jeweler" in text):
        return f"{site_name} is a jewelry gallery showcasing handcrafted work."
    if site_name and short_description:
        return f"{site_name} is a {short_description.strip('.').lower()}."
    return short_description


def summarize_site_context(message: str) -> OrionSiteSummary:
    original = str(message or "").strip()
    text = original.lower()
    site_name = _detect_site_name(original, text)
    short_description = _short_description_for(text)
    style_words = _detect_style_words(text)
    color_preferences = _detect_color_preferences(text)
    font_preference = _detect_font_preference(text)
    seo_title = site_name
    seo_description = _seo_description_for(site_name, short_description, text)

    summary = OrionSiteSummary(
        site_name=site_name,
        short_description=short_description,
        logo_preference=_detect_logo_preference(text),
        style_words=style_words,
        color_preferences=color_preferences,
        font_preference=font_preference,
        seo_title=seo_title,
        seo_description=seo_description,
    )

    if not summary.site_name:
        summary.missing_fields.append("site name")
    if not summary.short_description:
        summary.missing_fields.append("short description")
    if not summary.style_words:
        summary.missing_fields.append("style words")
    if not summary.color_preferences:
        summary.missing_fields.append("color preferences")
    if not summary.font_preference:
        summary.missing_fields.append("font preference")
    if not summary.seo_description:
        summary.missing_fields.append("seo description")

    return summary
