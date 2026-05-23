from __future__ import annotations

from app.schemas.orion import OrionSiteProfileSummary


def _includes_any(text: str, words: list[str]) -> bool:
    return any(word in text for word in words)


def _detect_site_type(text: str) -> str:
    if _includes_any(text, ["artist", "art", "portfolio", "jewelry", "jewellery", "maker"]):
        return "Artist portfolio"
    if _includes_any(text, ["photography", "photographer", "photos", "portraits"]):
        return "Photography portfolio"
    if _includes_any(text, ["business", "company", "service", "services"]):
        return "Business website"
    return ""


def _detect_business_type(text: str) -> str:
    if _includes_any(text, ["artist", "art", "jewelry", "jewellery", "maker"]):
        return "artist"
    if _includes_any(text, ["photography", "photographer", "photos", "portraits"]):
        return "photographer"
    if _includes_any(text, ["business", "company", "service", "services"]):
        return "business"
    return ""


def _detect_work(text: str) -> str:
    if _includes_any(text, ["jewelry", "jewellery"]):
        return "Jewelry"
    if _includes_any(text, ["painting", "paintings"]):
        return "Paintings"
    if _includes_any(text, ["sculpture", "sculptures"]):
        return "Sculpture"
    if _includes_any(text, ["photography", "photos", "portraits"]):
        return "Photography"
    if _includes_any(text, ["service", "services"]):
        return "Services"
    return ""


def _detect_audience(text: str) -> str:
    if _includes_any(text, ["customer", "customers", "client", "clients", "buyer", "buyers"]):
        return "Potential customers"
    if "people who might be interested" in text or "people interested" in text:
        return "Interested visitors"
    if _includes_any(text, ["collector", "collectors"]):
        return "Collectors"
    if _includes_any(text, ["family", "families", "parents"]):
        return "Families"
    return ""


def _detect_tone(text: str) -> list[str]:
    return [
        tone
        for tone in [
            "warm",
            "simple",
            "clean",
            "professional",
            "elegant",
            "playful",
            "luxury",
            "minimal",
            "friendly",
            "bold",
            "calm",
        ]
        if tone in text
    ]


def _suggest_profile_key(site_type: str) -> str:
    if site_type in {"Artist portfolio", "Photography portfolio"}:
        return "artist_portfolio"
    return "artist_portfolio"


def _suggest_templates(_: str) -> list[str]:
    return ["home", "content", "images", "contact"]


def _suggest_default_pages(_: str) -> list[str]:
    return ["Home", "Gallery", "About"]


def _suggest_asset_roles(_: str) -> list[str]:
    return ["gallery_image", "content_image", "hero_image"]


def _suggest_collections(text: str, work: str) -> list[str]:
    if work == "Jewelry":
        collections = ["rings", "necklaces", "earrings"]
        if "bracelet" in text or "bracelets" in text:
            collections.append("bracelets")
        return collections
    if work == "Paintings":
        return ["paintings"]
    if work == "Sculpture":
        return ["sculpture"]
    if work == "Photography":
        return ["portraits", "gallery"]
    return []


def summarize_site_profile_context(message: str) -> OrionSiteProfileSummary:
    text = str(message or "").strip().lower()
    site_type = _detect_site_type(text)
    work = _detect_work(text)
    summary = OrionSiteProfileSummary(
        suggested_profile_key=_suggest_profile_key(site_type),
        site_type=site_type,
        business_type=_detect_business_type(text),
        work=work,
        audience=_detect_audience(text),
        tone=_detect_tone(text),
        suggested_templates=_suggest_templates(site_type),
        suggested_default_pages=_suggest_default_pages(site_type),
        suggested_asset_roles=_suggest_asset_roles(site_type),
        suggested_collections=_suggest_collections(text, work),
        deferred_to_site_settings=["site_name", "logo", "colors", "fonts", "seo"],
    )

    if not summary.site_type:
        summary.missing_fields.append("site type")
    if not summary.work:
        summary.missing_fields.append("work")
    if not summary.audience:
        summary.missing_fields.append("audience")
    if not summary.business_type:
        summary.missing_fields.append("business type")
    if not summary.tone:
        summary.missing_fields.append("tone")

    return summary
