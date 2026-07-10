from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from app.models import SiteConfig
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
)
from app.services.site_config._defaults import default_site_config


def _object(value: Any, fallback: dict[str, Any]) -> dict[str, Any]:
    return value if isinstance(value, dict) else fallback


def _string(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


LogoMediaResolver = Callable[[str], Mapping[str, Any] | None]


def _resolve_identity_payload(
    identity_data: dict[str, Any],
    *,
    logo_media_resolver: LogoMediaResolver | None = None,
) -> dict[str, Any]:
    identity = dict(identity_data)
    logo_media_key = _string(identity.get("logo_media_key"))

    if logo_media_key and logo_media_resolver is not None:
        media = logo_media_resolver(logo_media_key)
        if media is not None:
            logo_path = _string(media.get("file_path"))
            logo_thumb_path = _string(media.get("thumb_path"))
            if logo_path:
                identity["logo_path"] = logo_path
            if logo_thumb_path:
                identity["logo_thumb_path"] = logo_thumb_path

    return identity


def normalize_theme_payload(
    theme_data: dict[str, Any] | None,
    *,
    defaults_theme: dict[str, Any],
    brand_site_name_font: str | None = None,
) -> dict[str, Any]:
    raw_theme = _object(theme_data, defaults_theme)
    empty: dict[str, Any] = {}
    default_fonts = _object(defaults_theme.get("fonts"), {})
    default_colors = _object(defaults_theme.get("colors"), {})
    default_page = _object(default_colors.get("page"), {})
    default_header = _object(default_colors.get("header"), {})
    default_footer = _object(default_colors.get("footer"), {})
    default_button = _object(default_colors.get("button"), {})
    default_layout = _object(defaults_theme.get("layout"), {})
    default_radius = _object(defaults_theme.get("radius"), {})

    raw_fonts = _object(raw_theme.get("fonts"), empty)
    primary_font = _string(raw_fonts.get("primary")) or _string(raw_theme.get("primary_font")) or _string(default_fonts.get("primary"))
    brand_font = _string(raw_fonts.get("brand")) or _string(brand_site_name_font)
    nav_font = _string(raw_fonts.get("nav"))

    raw_colors = _object(raw_theme.get("colors"), empty)
    raw_page = _object(raw_colors.get("page"), empty)
    raw_header = _object(raw_colors.get("header"), empty)
    raw_footer = _object(raw_colors.get("footer"), empty)
    raw_button = _object(raw_colors.get("button"), empty)

    page_bg = _string(raw_page.get("bg")) or _string(raw_colors.get("bg")) or _string(default_page.get("bg"))
    page_panel = _string(raw_page.get("panel")) or _string(raw_colors.get("panel")) or _string(default_page.get("panel"))
    page_text = _string(raw_page.get("text")) or _string(raw_colors.get("text")) or _string(default_page.get("text"))
    page_text_muted = _string(raw_page.get("text_muted")) or _string(raw_colors.get("text_muted")) or _string(default_page.get("text_muted"))
    page_border = _string(raw_page.get("border")) or _string(raw_colors.get("border")) or _string(default_page.get("border"))

    header_bg = _string(raw_header.get("bg")) or _string(default_header.get("bg")) or page_bg
    header_text = _string(raw_header.get("text")) or _string(default_header.get("text")) or page_text
    header_border = _string(raw_header.get("border")) or _string(raw_colors.get("border_soft")) or _string(default_header.get("border")) or page_border

    footer_bg = _string(raw_footer.get("bg")) or _string(default_footer.get("bg")) or page_panel
    footer_text = _string(raw_footer.get("text")) or _string(default_footer.get("text")) or page_text
    footer_border = _string(raw_footer.get("border")) or _string(raw_colors.get("border_soft")) or _string(default_footer.get("border")) or page_border

    button_bg = _string(raw_button.get("bg")) or _string(raw_colors.get("button_bg")) or _string(default_button.get("bg"))
    button_bg_hover = _string(raw_button.get("bg_hover")) or _string(raw_colors.get("button_bg_hover")) or _string(default_button.get("bg_hover"))
    button_text = _string(raw_button.get("text")) or _string(raw_colors.get("button_text")) or _string(default_button.get("text"))
    button_text_hover = _string(raw_button.get("text_hover")) or _string(raw_colors.get("button_text_hover")) or _string(default_button.get("text_hover"))

    raw_layout = _object(raw_theme.get("layout"), empty)
    raw_radius = _object(raw_theme.get("radius"), empty)

    return {
        "preset_key": _string(raw_theme.get("preset_key")),
        "fonts": {
            "primary": primary_font,
            "brand": brand_font,
            "nav": nav_font,
        },
        "primary_font": primary_font,
        "colors": {
            "page": {
                "bg": page_bg,
                "panel": page_panel,
                "text": page_text,
                "text_muted": page_text_muted,
                "border": page_border,
            },
            "header": {
                "bg": header_bg,
                "text": header_text,
                "border": header_border,
            },
            "footer": {
                "bg": footer_bg,
                "text": footer_text,
                "border": footer_border,
            },
            "button": {
                "bg": button_bg,
                "bg_hover": button_bg_hover,
                "text": button_text,
                "text_hover": button_text_hover,
            },
            "bg": page_bg,
            "panel": page_panel,
            "text": page_text,
            "text_muted": page_text_muted,
            "border": page_border,
            "border_soft": header_border or footer_border or page_border,
            "button_bg": button_bg,
            "button_bg_hover": button_bg_hover,
            "button_text": button_text,
            "button_text_hover": button_text_hover,
        },
        "layout": {
            "container_width": _string(raw_layout.get("container_width")) or _string(default_layout.get("container_width")),
            "content_width": _string(raw_layout.get("content_width")) or _string(default_layout.get("content_width")),
        },
        "radius": {
            "card": _string(raw_radius.get("card")) or _string(default_radius.get("card")),
            "button": _string(raw_radius.get("button")) or _string(default_radius.get("button")),
            "input": _string(raw_radius.get("input")) or _string(default_radius.get("input")),
        },
    }


def normalize_brand_payload(
    brand_data: dict[str, Any] | None,
    *,
    defaults_brand: dict[str, Any],
    normalized_theme: dict[str, Any],
) -> dict[str, Any]:
    raw_brand = _object(brand_data, defaults_brand)
    theme_fonts = _object(normalized_theme.get("fonts"), {})
    return {
        "site_name_font": _string(theme_fonts.get("brand")) or _string(raw_brand.get("site_name_font")) or _string(defaults_brand.get("site_name_font")),
    }


def serialize_site_config(
    row: SiteConfig,
    *,
    logo_media_resolver: LogoMediaResolver | None = None,
) -> SiteConfigRead:
    defaults = default_site_config()
    normalized_theme = normalize_theme_payload(
        _object(row.theme_json, defaults["theme"]),
        defaults_theme=defaults["theme"],
        brand_site_name_font=_string(_object(row.brand_json, defaults["brand"]).get("site_name_font")),
    )
    normalized_brand = normalize_brand_payload(
        _object(row.brand_json, defaults["brand"]),
        defaults_brand=defaults["brand"],
        normalized_theme=normalized_theme,
    )

    return SiteConfigRead(
        id=row.id,
        identity=SiteIdentity.model_validate(
            _resolve_identity_payload(
                _object(row.identity_json, defaults["identity"]),
                logo_media_resolver=logo_media_resolver,
            )
        ),
        brand=SiteBrand.model_validate(normalized_brand),
        theme=SiteTheme.model_validate(normalized_theme),
        seo_defaults=SiteSeoDefaults.model_validate(
            _object(row.seo_defaults_json, defaults["seo_defaults"])
        ),
        updated_at=row.updated_at,
    )
