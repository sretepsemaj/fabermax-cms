from __future__ import annotations

from typing import Any


SITE_PROFILE = "site_profile"
SITE_CONFIG = "site_config"
HEADER_NAV = "header_nav"
PAGES = "pages"
MEDIA = "media"
FOOTER = "footer"
CONTACT_PAGE = "contact_page"

CMS_DOMAIN_ORDER = [
    SITE_PROFILE,
    SITE_CONFIG,
    HEADER_NAV,
    PAGES,
    MEDIA,
    FOOTER,
]

DOMAIN_TOPICS: dict[str, list[str]] = {
    SITE_PROFILE: [
        "site type",
        "business type",
        "primary work",
        "audience",
        "starter pages",
        "templates",
        "media roles",
        "collections",
    ],
    SITE_CONFIG: [
        "site name",
        "logo",
        "colors",
        "fonts",
        "seo",
    ],
    HEADER_NAV: [
        "header",
        "navigation",
        "menu",
        "nav links",
    ],
    PAGES: [
        "page titles",
        "page paths",
        "page templates",
        "page content",
        "published status",
    ],
    MEDIA: [
        "media uploads",
        "media roles",
        "collections",
        "tags",
        "featured media",
    ],
    FOOTER: [
        "footer",
        "social links",
        "contact links",
        "copyright",
    ],
}


def normalize_context_token(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _setup_step_key(step_number: object) -> str | None:
    step = str(step_number or "").strip()
    return f"step_{step}" if step else None


def _step_domain_for_model(step: dict[str, object]) -> dict[str, Any]:
    context = step.get("assistant_context") if isinstance(step.get("assistant_context"), dict) else {}
    assert isinstance(context, dict)
    domain_key = str(step.get("domain_key", "") or "")

    return {
        "domain_key": domain_key,
        "title": step.get("title", ""),
        "setup_step": _setup_step_key(step.get("step")),
        "route": step.get("route", ""),
        "topics": DOMAIN_TOPICS.get(domain_key, []),
        "purpose": context.get("purpose") or step.get("short_description", ""),
    }


def cms_domains_for_model() -> list[dict[str, Any]]:
    from app.services.orion.admin_home.steps import get_admin_home_steps

    return [_step_domain_for_model(step) for step in get_admin_home_steps()]


def cms_context_for_model() -> dict[str, Any]:
    return {
        "domains": cms_domains_for_model(),
    }


def get_cms_domain(domain_key: str | None) -> dict[str, Any] | None:
    if not domain_key:
        return None

    for domain in cms_domains_for_model():
        if domain.get("domain_key") == domain_key:
            return domain
    return None
