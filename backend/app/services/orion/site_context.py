from __future__ import annotations

from typing import Any


SITE_PROFILE = "site_profile"
SITE_CONFIG = "site_config"
HEADER_NAV = "header_nav"
PAGES = "pages"
ASSETS = "assets"
FOOTER = "footer"
CONTACT_PAGE = "contact_page"

CMS_DOMAIN_ORDER = [
    SITE_PROFILE,
    SITE_CONFIG,
    HEADER_NAV,
    PAGES,
    ASSETS,
    FOOTER,
    CONTACT_PAGE,
]

CMS_DOMAINS: dict[str, dict[str, Any]] = {
    SITE_PROFILE: {
        "domain_key": SITE_PROFILE,
        "title": "Site Profile",
        "purpose": "Defines setup structure before visual configuration or page content.",
        "admin_path": "/admin/site-profile",
        "setup_step": "step_01",
        "owns": [
            "site_type",
            "business_type",
            "primary_work",
            "audience",
            "starter_pages",
            "starter_templates",
            "asset_roles",
            "asset_collections",
        ],
    },
    SITE_CONFIG: {
        "domain_key": SITE_CONFIG,
        "title": "Site Identity & Theme",
        "purpose": "Defines global site identity, visual defaults, component styling, and SEO defaults.",
        "admin_path": "/admin/site",
        "setup_step": "step_02",
        "owns": [
            "site_name",
            "logo",
            "typography",
            "site_theme",
            "component_layout",
            "component_style",
            "seo_defaults",
        ],
    },
    HEADER_NAV: {
        "domain_key": HEADER_NAV,
        "title": "Header Navigation",
        "purpose": "Controls header layout and how navigation appears and behaves.",
        "admin_path": "/admin/headerNav",
        "setup_step": None,
        "owns": [
            "header_layout",
            "navigation_display",
            "navigation_behavior",
            "nav_links_display",
        ],
    },
    PAGES: {
        "domain_key": PAGES,
        "title": "Pages",
        "purpose": "Controls page routes, templates, content, navigation membership, and page-level SEO.",
        "admin_path": "/admin/pages",
        "setup_step": "step_03",
        "owns": [
            "page_routes",
            "page_templates",
            "page_content",
            "page_sections",
            "page_seo",
            "navigation_membership",
        ],
    },
    ASSETS: {
        "domain_key": ASSETS,
        "title": "Assets",
        "purpose": "Controls uploaded files and concrete asset metadata.",
        "admin_path": "/admin/assets",
        "setup_step": "step_05",
        "owns": [
            "uploads",
            "asset_files",
            "asset_labels",
            "asset_metadata",
            "asset_collection_assignment",
        ],
    },
    FOOTER: {
        "domain_key": FOOTER,
        "title": "Footer",
        "purpose": "Controls footer layout, footer links, and footer legal/display text.",
        "admin_path": "/admin/footer",
        "setup_step": "step_06",
        "owns": [
            "footer_layout",
            "footer_links",
            "copyright_text",
            "footer_display",
        ],
    },
    CONTACT_PAGE: {
        "domain_key": CONTACT_PAGE,
        "title": "Contact Page",
        "purpose": "Controls contact-page content and contact-specific sections.",
        "admin_path": "/admin/pages/contact",
        "setup_step": None,
        "owns": [
            "contact_page_content",
            "contact_sections",
            "contact_form_content",
            "contact_details",
        ],
    },
}

CMS_TOPICS: dict[str, dict[str, Any]] = {
    "site_type": {
        "topic_key": "site_type",
        "label": "Site type",
        "owner_domain": SITE_PROFILE,
        "aliases": ["site type", "website type", "kind of site", "type of website"],
    },
    "business_type": {
        "topic_key": "business_type",
        "label": "Business type",
        "owner_domain": SITE_PROFILE,
        "aliases": ["business type", "project type", "kind of business", "what kind of business"],
    },
    "primary_work": {
        "topic_key": "primary_work",
        "label": "Primary work",
        "owner_domain": SITE_PROFILE,
        "aliases": ["primary work", "work", "what i do", "what they do", "services", "products", "offerings"],
    },
    "audience": {
        "topic_key": "audience",
        "label": "Audience",
        "owner_domain": SITE_PROFILE,
        "aliases": ["audience", "customers", "clients", "visitors", "who the site is for"],
    },
    "starter_pages": {
        "topic_key": "starter_pages",
        "label": "Starter pages",
        "owner_domain": SITE_PROFILE,
        "aliases": ["starter pages", "default pages", "pages to start with", "initial pages"],
    },
    "starter_templates": {
        "topic_key": "starter_templates",
        "label": "Starter templates",
        "owner_domain": SITE_PROFILE,
        "aliases": ["starter templates", "enabled templates", "page templates", "templates"],
    },
    "asset_roles": {
        "topic_key": "asset_roles",
        "label": "Asset roles",
        "owner_domain": SITE_PROFILE,
        "aliases": ["asset roles", "image roles", "file roles", "asset slots", "image slots"],
    },
    "asset_collections": {
        "topic_key": "asset_collections",
        "label": "Asset collections",
        "owner_domain": SITE_PROFILE,
        "aliases": ["asset collections", "collections", "content groups", "asset groups", "categories"],
    },
    "site_name": {
        "topic_key": "site_name",
        "label": "Site name",
        "owner_domain": SITE_CONFIG,
        "aliases": ["site name", "website name", "business name", "brand name"],
    },
    "logo": {
        "topic_key": "logo",
        "label": "Logo",
        "owner_domain": SITE_CONFIG,
        "aliases": ["logo", "logo path", "brand mark", "logomark"],
    },
    "typography": {
        "topic_key": "typography",
        "label": "Typography",
        "owner_domain": SITE_CONFIG,
        "aliases": ["typography", "font", "fonts", "primary font", "main font", "typeface"],
    },
    "site_theme": {
        "topic_key": "site_theme",
        "label": "Site theme",
        "owner_domain": SITE_CONFIG,
        "aliases": ["site theme", "theme", "colors", "color theme", "visual theme", "light theme", "dark theme"],
    },
    "component_layout": {
        "topic_key": "component_layout",
        "label": "Component layout",
        "owner_domain": SITE_CONFIG,
        "aliases": ["component layout", "layout width", "container width", "content width", "page width"],
    },
    "component_style": {
        "topic_key": "component_style",
        "label": "Component style",
        "owner_domain": SITE_CONFIG,
        "aliases": ["component style", "corner radius", "corners", "rounded corners", "buttons", "inputs"],
    },
    "seo_defaults": {
        "topic_key": "seo_defaults",
        "label": "SEO defaults",
        "owner_domain": SITE_CONFIG,
        "aliases": ["seo", "seo defaults", "search description", "seo title", "meta description", "search preview"],
    },
    "header_layout": {
        "topic_key": "header_layout",
        "label": "Header layout",
        "owner_domain": HEADER_NAV,
        "aliases": ["header", "header layout", "top bar", "site header"],
    },
    "navigation_display": {
        "topic_key": "navigation_display",
        "label": "Navigation display",
        "owner_domain": HEADER_NAV,
        "aliases": ["navigation", "nav display", "menu display", "nav links", "menu links"],
    },
    "navigation_behavior": {
        "topic_key": "navigation_behavior",
        "label": "Navigation behavior",
        "owner_domain": HEADER_NAV,
        "aliases": ["nav behavior", "navigation behavior", "mobile menu", "sticky header", "dropdown"],
    },
    "page_routes": {
        "topic_key": "page_routes",
        "label": "Page routes",
        "owner_domain": PAGES,
        "aliases": ["page routes", "page paths", "urls", "slugs"],
    },
    "page_content": {
        "topic_key": "page_content",
        "label": "Page content",
        "owner_domain": PAGES,
        "aliases": ["page content", "copy", "text content", "sections", "page sections"],
    },
    "page_templates": {
        "topic_key": "page_templates",
        "label": "Page templates",
        "owner_domain": PAGES,
        "aliases": ["page template", "page templates", "template for page"],
    },
    "page_seo": {
        "topic_key": "page_seo",
        "label": "Page SEO",
        "owner_domain": PAGES,
        "aliases": ["page seo", "page search title", "page search description"],
    },
    "uploads": {
        "topic_key": "uploads",
        "label": "Uploads",
        "owner_domain": ASSETS,
        "aliases": ["uploads", "upload files", "uploaded files", "media library"],
    },
    "asset_files": {
        "topic_key": "asset_files",
        "label": "Asset files",
        "owner_domain": ASSETS,
        "aliases": ["asset files", "images", "files", "photos", "documents"],
    },
    "asset_metadata": {
        "topic_key": "asset_metadata",
        "label": "Asset metadata",
        "owner_domain": ASSETS,
        "aliases": ["asset metadata", "image alt text", "file details", "asset labels"],
    },
    "footer_layout": {
        "topic_key": "footer_layout",
        "label": "Footer layout",
        "owner_domain": FOOTER,
        "aliases": ["footer", "footer layout", "bottom section"],
    },
    "footer_links": {
        "topic_key": "footer_links",
        "label": "Footer links",
        "owner_domain": FOOTER,
        "aliases": ["footer links", "footer navigation", "bottom links"],
    },
    "copyright_text": {
        "topic_key": "copyright_text",
        "label": "Copyright text",
        "owner_domain": FOOTER,
        "aliases": ["copyright", "copyright text", "legal text"],
    },
    "contact_page_content": {
        "topic_key": "contact_page_content",
        "label": "Contact page content",
        "owner_domain": CONTACT_PAGE,
        "aliases": ["contact page", "contact page content", "contact copy"],
    },
    "contact_details": {
        "topic_key": "contact_details",
        "label": "Contact details",
        "owner_domain": CONTACT_PAGE,
        "aliases": ["contact details", "phone", "email", "address", "hours", "location"],
    },
    "contact_form_content": {
        "topic_key": "contact_form_content",
        "label": "Contact form content",
        "owner_domain": CONTACT_PAGE,
        "aliases": ["contact form", "form fields", "message form", "inquiry form"],
    },
}


def normalize_context_token(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def cms_domains_for_model() -> list[dict[str, Any]]:
    return [
        {
            "domain_key": domain_key,
            "title": domain["title"],
            "purpose": domain["purpose"],
            "admin_path": domain["admin_path"],
            "setup_step": domain["setup_step"],
            "owns": domain["owns"],
        }
        for domain_key in CMS_DOMAIN_ORDER
        for domain in [CMS_DOMAINS[domain_key]]
    ]


def cms_topics_for_model() -> list[dict[str, Any]]:
    return [
        {
            "topic_key": topic_key,
            "label": topic["label"],
            "owner_domain": topic["owner_domain"],
            "aliases": topic["aliases"],
        }
        for topic_key, topic in CMS_TOPICS.items()
    ]


def cms_context_for_model() -> dict[str, Any]:
    return {
        "domains": cms_domains_for_model(),
        "topics": cms_topics_for_model(),
        "rules": [
            "Use canonical domain_key and topic_key values for routing decisions.",
            "Use titles and labels only for admin-facing text.",
            "If an active card does not own a topic, resolve ownership through this global CMS context.",
        ],
    }


def find_cms_topic_key(value: str) -> str | None:
    token = normalize_context_token(value)
    if not token:
        return None

    for topic_key, topic in CMS_TOPICS.items():
        if token == normalize_context_token(topic_key):
            return topic_key
        if token == normalize_context_token(str(topic.get("label", ""))):
            return topic_key
        for alias in topic.get("aliases", []):
            if token == normalize_context_token(str(alias)):
                return topic_key
    return None


def get_cms_topic(topic_key: str) -> dict[str, Any] | None:
    return CMS_TOPICS.get(topic_key)


def get_cms_topic_owner(topic_key: str) -> str | None:
    topic = get_cms_topic(topic_key)
    if topic is None:
        return None
    owner = topic.get("owner_domain")
    return str(owner) if owner else None


def get_cms_domain(domain_key: str) -> dict[str, Any] | None:
    return CMS_DOMAINS.get(domain_key)
