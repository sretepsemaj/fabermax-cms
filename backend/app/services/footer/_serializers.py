from __future__ import annotations

from typing import Any

from app.models.footer import FooterSettings
from app.schemas.site_config import SiteConfigRead
from app.services.footer._normalizers import normalize_footer_content


def serialize_footer(settings: FooterSettings) -> dict[str, Any]:
    return {
        "id": settings.id,
        "enabled": settings.enabled,
        "layout_preset": settings.layout_preset,
        "content_width": settings.content_width,
        "background_color": settings.background_color,
        "text_color": settings.text_color,
        "text_direction": settings.text_direction,
        "show_logo": settings.show_logo,
        "show_site_name": settings.show_site_name,
        "brand_layout": settings.brand_layout,
        "logo_max_height": settings.logo_max_height,
        "show_page_links": settings.show_page_links,
        "show_custom_links": settings.show_custom_links,
        "link_layout": settings.link_layout,
        "show_tagline": settings.show_tagline,
        "show_social_links": settings.show_social_links,
        "show_copyright": settings.show_copyright,
        "show_top_border": settings.show_top_border,
        "border_color": settings.border_color,
        "border_thickness": settings.border_thickness,
        "content_json": normalize_footer_content(settings.content_json),
        "updated_at": settings.updated_at,
    }


def _non_empty_string(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip()
    return normalized or None


def serialize_footer_with_site_defaults(
    settings: FooterSettings,
    site_config: SiteConfigRead,
) -> dict[str, Any]:
    payload = serialize_footer(settings)

    theme_colors = site_config.theme.colors
    footer_colors = theme_colors.footer if theme_colors else None

    footer_bg = _non_empty_string(footer_colors.bg if footer_colors else None)
    footer_text = _non_empty_string(footer_colors.text if footer_colors else None)
    footer_border = _non_empty_string(footer_colors.border if footer_colors else None)

    payload["background_color"] = _non_empty_string(payload.get("background_color")) or footer_bg
    payload["text_color"] = _non_empty_string(payload.get("text_color")) or footer_text
    payload["border_color"] = _non_empty_string(payload.get("border_color")) or footer_border

    return payload
