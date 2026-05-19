from __future__ import annotations

from typing import Any

from app.models.footer import FooterSettings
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
