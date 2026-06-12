from __future__ import annotations

from datetime import UTC, datetime

from app.models.footer import FooterSettings
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
    SiteThemeColors,
    SiteThemeFooterColors,
)
from app.services.footer._normalizers import normalize_footer_content
from app.services.footer._serializers import serialize_footer_with_site_defaults


def build_site_config() -> SiteConfigRead:
    return SiteConfigRead(
        id=1,
        updated_at=datetime.now(UTC),
        identity=SiteIdentity(site_name="Hello World"),
        brand=SiteBrand(site_name_font=None),
        theme=SiteTheme(
            colors=SiteThemeColors(
                footer=SiteThemeFooterColors(
                    bg="#e7efc2",
                    text="#314120",
                    border="#7a8b4d",
                )
            ),
        ),
        seo_defaults=SiteSeoDefaults(),
    )


def build_footer_settings() -> FooterSettings:
    return FooterSettings(
        id=1,
        enabled=True,
        layout_preset="brand-links-copyright",
        content_width="site",
        background_color=None,
        text_color=None,
        text_direction="ltr",
        show_logo=False,
        show_site_name=True,
        brand_layout="stacked",
        logo_max_height="sm",
        show_page_links=True,
        show_custom_links=False,
        link_layout="inline",
        show_tagline=False,
        show_social_links=False,
        show_copyright=True,
        show_top_border=True,
        border_color=None,
        border_thickness="thin",
        content_json=normalize_footer_content({}),
        updated_at=datetime.now(UTC),
    )


def test_footer_inherits_site_config_defaults_when_local_fields_are_blank() -> None:
    payload = serialize_footer_with_site_defaults(build_footer_settings(), build_site_config())

    assert payload["background_color"] == "#e7efc2"
    assert payload["text_color"] == "#314120"
    assert payload["border_color"] == "#7a8b4d"


def test_footer_keeps_local_overrides_when_populated() -> None:
    settings = build_footer_settings()
    settings.background_color = "#0f172a"
    settings.text_color = "#f8fafc"
    settings.border_color = "#334155"

    payload = serialize_footer_with_site_defaults(settings, build_site_config())

    assert payload["background_color"] == "#0f172a"
    assert payload["text_color"] == "#f8fafc"
    assert payload["border_color"] == "#334155"
