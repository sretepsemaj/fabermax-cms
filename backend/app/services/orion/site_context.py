from __future__ import annotations

from typing import Any


CMS_DOMAINS: dict[str, dict[str, Any]] = {
    "site_profile": {
        "title": "Site Profile",
        "purpose": "Defines the site's setup structure before visual configuration or page content.",
        "owns": [
            "site type",
            "business type",
            "primary work",
            "audience",
            "starter pages",
            "starter templates",
            "asset roles",
            "asset collections",
        ],
    },
    "site_config": {
        "title": "Site Identity & Theme",
        "purpose": "Defines global site identity, visual defaults, component styling, and SEO defaults.",
        "owns": [
            "site name",
            "logo",
            "typography",
            "site theme",
            "component layout",
            "component style",
            "SEO defaults",
        ],
    },
    "header_nav": {
        "title": "Header Navigation",
        "purpose": "Controls the header layout and how navigation appears and behaves.",
        "owns": [
            "header layout",
            "navigation display",
            "navigation behavior",
            "nav links display",
        ],
    },
    "pages": {
        "title": "Pages",
        "purpose": "Controls page routes, templates, content, navigation membership, and page-level SEO.",
        "owns": [
            "page routes",
            "page templates",
            "page content",
            "page sections",
            "page SEO",
            "navigation membership",
        ],
    },
    "assets": {
        "title": "Assets",
        "purpose": "Controls uploaded files and concrete asset metadata.",
        "owns": [
            "uploads",
            "asset files",
            "asset labels",
            "asset metadata",
            "asset collection assignment",
        ],
    },
    "footer": {
        "title": "Footer",
        "purpose": "Controls the footer layout, footer links, and footer legal/display text.",
        "owns": [
            "footer layout",
            "footer links",
            "copyright text",
            "footer display",
        ],
    },
    "contact_page": {
        "title": "Contact Page",
        "purpose": "Controls contact-page content and contact-specific sections.",
        "owns": [
            "contact page content",
            "contact sections",
            "contact form content",
            "contact details shown on the page",
        ],
    },
}


CMS_TOPIC_ROUTES: dict[str, str] = {
    "site type": "site_profile",
    "business type": "site_profile",
    "primary work": "site_profile",
    "audience": "site_profile",
    "starter pages": "site_profile",
    "starter templates": "site_profile",
    "asset roles": "site_profile",
    "asset collections": "site_profile",
    "site name": "site_config",
    "logo": "site_config",
    "typography": "site_config",
    "fonts": "site_config",
    "colors": "site_config",
    "theme": "site_config",
    "site theme": "site_config",
    "component layout": "site_config",
    "component style": "site_config",
    "corner radius": "site_config",
    "SEO": "site_config",
    "SEO defaults": "site_config",
    "search description": "site_config",
    "header": "header_nav",
    "header layout": "header_nav",
    "navigation": "header_nav",
    "nav behavior": "header_nav",
    "pages": "pages",
    "page content": "pages",
    "page templates": "pages",
    "page SEO": "pages",
    "uploads": "assets",
    "asset files": "assets",
    "asset labels": "assets",
    "footer": "footer",
    "footer layout": "footer",
    "footer links": "footer",
    "copyright": "footer",
    "contact page": "contact_page",
    "contact details": "contact_page",
    "contact sections": "contact_page",
    "contact form": "contact_page",
}


def cms_domains_for_model() -> dict[str, dict[str, Any]]:
    return CMS_DOMAINS


def cms_topic_routes_for_model() -> dict[str, str]:
    return CMS_TOPIC_ROUTES
