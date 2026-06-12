from __future__ import annotations

from datetime import UTC, datetime

from app.models.header_nav import HeaderNavSettings
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
    SiteThemeColors,
    SiteThemeFonts,
    SiteThemeHeaderColors,
)
from app.services.header_nav._serializers import serialize_header_nav_with_site_defaults

# pytest run from the backend...
# PYTHONPATH=/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend pytest tests/api/admin/header_nav/test_site_config_inheritance.py -q


def build_site_config() -> SiteConfigRead:
    return SiteConfigRead(
        id=1,
        updated_at=datetime.now(UTC),
        identity=SiteIdentity(site_name="Hello World"),
        brand=SiteBrand(site_name_font=None),
        theme=SiteTheme(
            fonts=SiteThemeFonts(
                primary="Inter, system-ui, sans-serif",
                brand="Cormorant Garamond, serif",
                nav="Space Grotesk, system-ui, sans-serif",
            ),
            colors=SiteThemeColors(
                header=SiteThemeHeaderColors(
                    bg="#ffffff",
                    text="#111827",
                    border="#e5e7eb",
                )
            ),
        ),
        seo_defaults=SiteSeoDefaults(),
    )


def build_header_settings() -> HeaderNavSettings:
    return HeaderNavSettings(
        id=1,
        layout_preset="logo-site-inline-split",
        sticky=False,
        header_height="standard",
        background_color=None,
        content_width="site",
        text_direction="ltr",
        show_site_name_with_logo=True,
        brand_font_size="md",
        brand_font_weight="semibold",
        brand_letter_spacing="normal",
        brand_font_color=None,
        brand_gap="normal",
        brand_max_logo_height="md",
        nav_font_family=None,
        nav_font_size="md",
        nav_font_weight="normal",
        nav_text_transform="none",
        nav_letter_spacing="normal",
        link_spacing="normal",
        nav_font_color=None,
        nav_hover_color=None,
        show_bottom_border=True,
        border_color=None,
        border_thickness="thin",
        updated_at=datetime.now(UTC),
    )


def test_header_nav_inherits_site_config_defaults_when_local_fields_are_blank() -> None:
    payload = serialize_header_nav_with_site_defaults(build_header_settings(), build_site_config())

    assert payload["background_color"] == "#ffffff"
    assert payload["nav_font_family"] == "Space Grotesk, system-ui, sans-serif"
    assert payload["nav_font_color"] == "#111827"
    assert payload["brand_font_color"] == "#111827"
    assert payload["nav_hover_color"] == "#111827"
    assert payload["border_color"] == "#e5e7eb"


def test_header_nav_keeps_local_overrides_when_populated() -> None:
    settings = build_header_settings()
    settings.background_color = "#0f172a"
    settings.nav_font_family = "Oswald, sans-serif"
    settings.nav_font_color = "#f8fafc"
    settings.brand_font_color = "#e2e8f0"
    settings.nav_hover_color = "#cbd5e1"
    settings.border_color = "#334155"

    payload = serialize_header_nav_with_site_defaults(settings, build_site_config())

    assert payload["background_color"] == "#0f172a"
    assert payload["nav_font_family"] == "Oswald, sans-serif"
    assert payload["nav_font_color"] == "#f8fafc"
    assert payload["brand_font_color"] == "#e2e8f0"
    assert payload["nav_hover_color"] == "#cbd5e1"
    assert payload["border_color"] == "#334155"
