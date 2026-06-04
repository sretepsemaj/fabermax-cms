from __future__ import annotations

import re
from typing import Any

from app.services.orion.admin_home.steps import get_admin_home_step
from app.services.orion.site_context import (
    CONTACT_PAGE,
    FOOTER,
    HEADER_NAV,
    MEDIA,
    PAGES,
    SITE_CONFIG,
    SITE_PROFILE,
    cms_domains_for_model,
    get_cms_domain,
    normalize_context_token,
)


DOMAIN_ALIASES: dict[str, str] = {
    "identity": SITE_CONFIG,
    "site identity": SITE_CONFIG,
    "theme": SITE_CONFIG,
    "branding": SITE_CONFIG,
    "header": HEADER_NAV,
    "navigation": HEADER_NAV,
    "nav": HEADER_NAV,
    "menu": HEADER_NAV,
    "images": MEDIA,
    "image": MEDIA,
    "photos": MEDIA,
    "photo": MEDIA,
    "uploads": MEDIA,
    "upload": MEDIA,
    "bottom": FOOTER,
    "launch": FOOTER,
    "publish": FOOTER,
}

# Admin Home owns topic matching because this is where we decide which rich step
# context to inject. The global site_context module only builds domain context.
ADMIN_HOME_TOPICS: dict[str, dict[str, object]] = {
    "site_type": {
        "label": "Site type",
        "owner_domain": SITE_PROFILE,
        "aliases": ["site type", "website type", "kind of site", "type of website"],
    },
    "business_type": {
        "label": "Business type",
        "owner_domain": SITE_PROFILE,
        "aliases": ["business type", "project type", "kind of business", "what kind of business"],
    },
    "primary_work": {
        "label": "Primary work",
        "owner_domain": SITE_PROFILE,
        "aliases": ["primary work", "work", "what i do", "what they do", "services", "products", "offerings"],
    },
    "audience": {
        "label": "Audience",
        "owner_domain": SITE_PROFILE,
        "aliases": ["audience", "customers", "clients", "visitors", "who the site is for"],
    },
    "starter_pages": {
        "label": "Starter pages",
        "owner_domain": SITE_PROFILE,
        "aliases": ["starter pages", "default pages", "pages to start with", "initial pages"],
    },
    "starter_templates": {
        "label": "Starter templates",
        "owner_domain": SITE_PROFILE,
        "aliases": ["starter templates", "enabled templates", "page templates", "templates"],
    },
    "media_roles": {
        "label": "Media roles",
        "owner_domain": SITE_PROFILE,
        "aliases": ["media roles", "image roles", "file roles", "media slots", "image slots"],
    },
    "media_collections": {
        "label": "Media collections",
        "owner_domain": SITE_PROFILE,
        "aliases": ["media collections", "collections", "content groups", "media groups", "categories"],
    },
    "site_name": {
        "label": "Site name",
        "owner_domain": SITE_CONFIG,
        "aliases": ["site name", "website name", "business name", "brand name"],
    },
    "logo": {
        "label": "Logo",
        "owner_domain": SITE_CONFIG,
        "aliases": ["logo", "logo path", "brand mark", "logomark"],
    },
    "typography": {
        "label": "Typography",
        "owner_domain": SITE_CONFIG,
        "aliases": ["typography", "font", "fonts", "primary font", "main font", "typeface"],
    },
    "site_theme": {
        "label": "Site theme",
        "owner_domain": SITE_CONFIG,
        "aliases": ["site theme", "theme", "colors", "color theme", "visual theme", "light theme", "dark theme"],
    },
    "component_layout": {
        "label": "Component layout",
        "owner_domain": SITE_CONFIG,
        "aliases": ["component layout", "layout width", "container width", "content width", "page width"],
    },
    "component_style": {
        "label": "Component style",
        "owner_domain": SITE_CONFIG,
        "aliases": ["component style", "corner radius", "corners", "rounded corners", "buttons", "inputs"],
    },
    "seo_defaults": {
        "label": "SEO defaults",
        "owner_domain": SITE_CONFIG,
        "aliases": ["seo", "seo defaults", "search description", "seo title", "meta description", "search preview"],
    },
    "header_layout": {
        "label": "Header layout",
        "owner_domain": HEADER_NAV,
        "aliases": ["header", "header layout", "top bar", "site header"],
    },
    "navigation_display": {
        "label": "Navigation display",
        "owner_domain": HEADER_NAV,
        "aliases": ["navigation", "nav display", "menu display", "nav links", "menu links", "menu"],
    },
    "navigation_behavior": {
        "label": "Navigation behavior",
        "owner_domain": HEADER_NAV,
        "aliases": ["nav behavior", "navigation behavior", "mobile menu", "sticky header", "dropdown"],
    },
    "page_routes": {
        "label": "Page routes",
        "owner_domain": PAGES,
        "aliases": ["page routes", "page paths", "urls", "slugs"],
    },
    "page_content": {
        "label": "Page content",
        "owner_domain": PAGES,
        "aliases": ["page content", "copy", "text content", "sections", "page sections"],
    },
    "page_templates": {
        "label": "Page templates",
        "owner_domain": PAGES,
        "aliases": ["page template", "page templates", "template for page"],
    },
    "page_seo": {
        "label": "Page SEO",
        "owner_domain": PAGES,
        "aliases": ["page seo", "page search title", "page search description"],
    },
    "uploads": {
        "label": "Uploads",
        "owner_domain": MEDIA,
        "aliases": ["uploads", "upload", "upload files", "uploaded files", "media library"],
    },
    "media_files": {
        "label": "Media files",
        "owner_domain": MEDIA,
        "aliases": ["media files", "images", "image", "files", "photos", "photo", "documents"],
    },
    "media_metadata": {
        "label": "Media metadata",
        "owner_domain": MEDIA,
        "aliases": ["media metadata", "image alt text", "file details", "media labels"],
    },
    "footer_layout": {
        "label": "Footer layout",
        "owner_domain": FOOTER,
        "aliases": ["footer", "footer layout", "bottom section"],
    },
    "footer_links": {
        "label": "Footer links",
        "owner_domain": FOOTER,
        "aliases": ["footer links", "footer navigation", "bottom links", "social links"],
    },
    "copyright_text": {
        "label": "Copyright text",
        "owner_domain": FOOTER,
        "aliases": ["copyright", "copyright text", "legal text"],
    },
    "contact_page_content": {
        "label": "Contact page content",
        "owner_domain": PAGES,
        "aliases": ["contact page", "contact page content", "contact copy"],
    },
    "contact_details": {
        "label": "Contact details",
        "owner_domain": PAGES,
        "aliases": ["contact details", "phone", "email", "address", "hours", "location"],
    },
    "contact_form_content": {
        "label": "Contact form content",
        "owner_domain": PAGES,
        "aliases": ["contact form", "form fields", "message form", "inquiry form"],
    },
}


def _search_token(value: str) -> str:
    return normalize_context_token(re.sub(r"[^a-zA-Z0-9_ -]+", " ", str(value or "")))


def _phrase_in_message(phrase: str, message: str) -> bool:
    normalized_phrase = _search_token(phrase)
    if not normalized_phrase:
        return False
    return f" {normalized_phrase} " in f" {message} "


def _domain_for_step(domain_key: str | None) -> str | None:
    if domain_key == CONTACT_PAGE:
        return PAGES
    return domain_key


def get_admin_home_topic(topic_key: str | None) -> dict[str, Any] | None:
    if not topic_key:
        return None
    topic = ADMIN_HOME_TOPICS.get(topic_key)
    if topic is None:
        return None
    return {"topic_key": topic_key, **topic}


def get_admin_home_topic_owner(topic_key: str | None) -> str | None:
    topic = get_admin_home_topic(topic_key)
    if topic is None:
        return None
    owner = topic.get("owner_domain")
    return str(owner) if owner else None


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item) for item in value if str(item).strip()]


def _match_topic(message: str) -> tuple[str | None, str | None]:
    compact_message = _search_token(message)
    best_topic: str | None = None
    best_phrase = ""

    for topic_key, topic in ADMIN_HOME_TOPICS.items():
        phrases = [
            topic_key,
            str(topic.get("label", "")),
            *_string_list(topic.get("aliases")),
        ]
        for phrase in phrases:
            normalized_phrase = _search_token(phrase)
            if _phrase_in_message(normalized_phrase, compact_message) and len(normalized_phrase) > len(best_phrase):
                best_topic = topic_key
                best_phrase = normalized_phrase

    return best_topic, best_phrase or None


def _match_domain(message: str) -> tuple[str | None, str | None]:
    compact_message = _search_token(message)

    for alias, domain_key in DOMAIN_ALIASES.items():
        if _phrase_in_message(alias, compact_message):
            return domain_key, alias

    for domain in cms_domains_for_model():
        domain_key = str(domain.get("domain_key", ""))
        phrases = [domain_key, str(domain.get("title", ""))]
        for phrase in phrases:
            if _phrase_in_message(phrase, compact_message):
                return _domain_for_step(domain_key), phrase

    return None, None


def _admin_home_domain_override(message: str, topic_key: str | None, domain_key: str | None) -> str | None:
    compact_message = _search_token(message)

    if topic_key in {"media_roles", "media_collections"} and _phrase_in_message("media", compact_message):
        return MEDIA

    if topic_key == "starter_templates" and (
        _phrase_in_message("page template", compact_message) or _phrase_in_message("templates", compact_message)
    ):
        return PAGES

    return domain_key


def select_admin_home_context(message: str) -> dict[str, object]:
    topic_key, topic_match = _match_topic(message)
    owner_domain = _domain_for_step(get_admin_home_topic_owner(topic_key)) if topic_key else None
    domain_key, domain_match = _match_domain(message)
    selected_domain = _admin_home_domain_override(message, topic_key, owner_domain or domain_key)
    step = get_admin_home_step(selected_domain)

    confidence = "low"
    reason = "no_context_match"
    if topic_key and step:
        confidence = "high"
        reason = "matched_topic_alias"
    elif selected_domain and step:
        confidence = "medium"
        reason = "matched_domain_alias"

    return {
        "matched": bool(step),
        "domain_key": selected_domain,
        "page_key": step.get("page_key") if step else selected_domain,
        "topic_key": topic_key,
        "topic": get_admin_home_topic(topic_key),
        "domain": get_cms_domain(selected_domain),
        "step": step,
        "match": {
            "topic_phrase": topic_match,
            "domain_phrase": domain_match,
            "reason": reason,
            "confidence": confidence,
        },
    }
