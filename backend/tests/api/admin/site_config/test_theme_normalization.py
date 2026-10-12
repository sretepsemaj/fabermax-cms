from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from typing import cast

from app.models import SiteConfig
from app.services.site_config._defaults import default_site_config
from app.services.site_config._serializers import (
    normalize_theme_payload,
    serialize_site_config,
)


def test_normalize_theme_payload_rehydrates_nested_surfaces_from_flat_compatibility_fields() -> None:
    defaults = default_site_config()

    normalized = normalize_theme_payload(
        {
            "preset_key": "legacy-flat",
            "primary_font": "Inter, system-ui, sans-serif",
            "colors": {
                "bg": "#f8fafc",
                "panel": "#ffffff",
                "text": "#0f172a",
                "text_muted": "#475569",
                "border": "#cbd5e1",
                "border_soft": "#e2e8f0",
                "button_bg": "#111827",
                "button_bg_hover": "#1f2937",
                "button_text": "#ffffff",
                "button_text_hover": "#f9fafb",
            },
        },
        defaults_theme=defaults["theme"],
        brand_site_name_font="Playfair Display, system-ui, sans-serif",
    )

    assert normalized["fonts"]["primary"] == "Inter, system-ui, sans-serif"
    assert normalized["fonts"]["brand"] == "Playfair Display, system-ui, sans-serif"
    assert normalized["colors"]["page"]["bg"] == "#f8fafc"
    assert normalized["colors"]["page"]["panel"] == "#ffffff"
    assert normalized["colors"]["header"]["bg"] == defaults["theme"]["colors"]["header"]["bg"]
    assert normalized["colors"]["footer"]["bg"] == defaults["theme"]["colors"]["footer"]["bg"]
    assert normalized["colors"]["button"]["bg"] == "#111827"
    assert normalized["colors"]["button"]["bg_hover"] == "#1f2937"


def test_serialize_site_config_normalizes_legacy_row_shape_for_consumers() -> None:
    row = cast(SiteConfig, SimpleNamespace(
        id=1,
        identity_json={
            "site_name": "Legacy Site",
            "logo_path": None,
            "logo_alt_text": "Legacy Site",
        },
        brand_json={
            "site_name_font": "Playfair Display, system-ui, sans-serif",
        },
        theme_json={
            "preset_key": "legacy-flat",
            "primary_font": "Inter, system-ui, sans-serif",
            "colors": {
                "bg": "#f8fafc",
                "panel": "#ffffff",
                "text": "#0f172a",
                "text_muted": "#475569",
                "border": "#cbd5e1",
                "border_soft": "#e2e8f0",
                "button_bg": "#111827",
                "button_bg_hover": "#1f2937",
                "button_text": "#ffffff",
                "button_text_hover": "#f9fafb",
            },
        },
        seo_defaults_json={
            "title": None,
            "description": None,
        },
        updated_at=datetime.now(UTC),
    ))

    payload = serialize_site_config(row)

    assert payload.theme.fonts is not None
    assert payload.theme.fonts.primary == "Inter, system-ui, sans-serif"
    assert payload.theme.fonts.brand == "Playfair Display, system-ui, sans-serif"
    assert payload.theme.colors is not None
    assert payload.theme.colors.page is not None
    assert payload.theme.colors.header is not None
    assert payload.theme.colors.footer is not None
    assert payload.theme.colors.button is not None
    assert payload.theme.colors.button.bg == "#111827"


def test_serialize_site_config_keeps_optional_brand_and_nav_fonts_null() -> None:
    row = cast(SiteConfig, SimpleNamespace(
        id=1,
        identity_json={
            "site_name": "Hello World",
            "logo_path": None,
            "logo_alt_text": "Hello World",
        },
        brand_json={
            "site_name_font": None,
        },
        theme_json={
            "preset_key": "light",
            "fonts": {
                "primary": "Inter, system-ui, sans-serif",
                "brand": None,
                "nav": None,
            },
            "primary_font": "Inter, system-ui, sans-serif",
        },
        seo_defaults_json={
            "title": None,
            "description": None,
        },
        updated_at=datetime.now(UTC),
    ))

    payload = serialize_site_config(row)

    assert payload.theme.fonts is not None
    assert payload.theme.fonts.primary == "Inter, system-ui, sans-serif"
    assert payload.theme.fonts.brand is None
    assert payload.theme.fonts.nav is None
    assert payload.brand.site_name_font is None
