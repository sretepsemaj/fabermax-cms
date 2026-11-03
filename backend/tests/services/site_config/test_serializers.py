from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any, cast

from app.models import SiteConfig
from app.services.site_config._defaults import default_site_config
from app.services.site_config._serializers import serialize_site_config


def _row(*, identity: dict[str, Any] | None = None, theme: dict[str, Any] | None = None) -> SiteConfig:
    return cast(SiteConfig, SimpleNamespace(
        id=1,
        identity_json=identity or {"site_name": "Example", "logo_media_key": None, "logo_alt_text": None},
        theme_json=theme or {},
        seo_defaults_json={"title": None, "description": None},
        updated_at=datetime.now(UTC),
    ))


def test_serialize_site_config_keeps_optional_brand_and_nav_fonts_null() -> None:
    row = _row(theme={"fonts": {"primary": "Inter, sans-serif", "brand": None, "nav": None}})

    fonts = serialize_site_config(row).theme.fonts

    assert fonts is not None
    assert (fonts.primary, fonts.brand, fonts.nav) == ("Inter, sans-serif", None, None)


def test_serialize_site_config_ignores_leftover_flat_mirrors() -> None:
    # Migration 0004 folds these away; a leftover must never override a value.
    row = _row(theme={"primary_font": "Inter", "colors": {"bg": "#000000", "button_bg": "#111111"}})
    defaults = default_site_config()["theme"]

    theme = serialize_site_config(row).theme.model_dump()

    assert theme["fonts"]["primary"] == defaults["fonts"]["primary"]
    assert theme["colors"]["page"]["bg"] == defaults["colors"]["page"]["bg"]
    assert theme["colors"]["button"]["bg"] == defaults["colors"]["button"]["bg"]
    assert "primary_font" not in theme


def test_serialize_site_config_never_serves_stored_logo_paths() -> None:
    row = _row(identity={"site_name": "Example", "logo_path": "/stale.webp", "logo_thumb_path": "/stale-thumb.webp"})

    identity = serialize_site_config(row).identity

    assert identity.logo_path is None
    assert identity.logo_thumb_path is None


def test_serialize_site_config_resolves_logo_paths_from_media_key() -> None:
    row = _row(identity={"site_name": "Example", "logo_media_key": "logo"})
    media = {"logo": {"file_path": "/media/logo.webp", "thumb_path": "/media/logo-thumb.webp"}}

    identity = serialize_site_config(row, logo_media_resolver=media.get).identity

    assert (identity.logo_path, identity.logo_thumb_path) == ("/media/logo.webp", "/media/logo-thumb.webp")


def test_a_site_without_a_palette_reads_one_from_its_colors() -> None:
    row = _row(theme={"colors": {"page": {"bg": "#ffffff"}, "button": {"bg": "#0f766e"}}})

    palette = serialize_site_config(row).theme.colors.palette  # type: ignore[union-attr]

    assert palette is not None
    assert (palette.source, palette.background, palette.brand) == ("site_colors", "#ffffff", "#0f766e")
    assert palette.worked_out is not None


def test_a_stored_palette_is_read_as_stored() -> None:
    stored = {
        "background": "#FFFFFF", "surface": "#f4f4f5", "text": "#18181b", "soft_text": "#52525b",
        "brand": "#be123c", "accent": "#0f766e", "dark": "#18181b", "source": "orion",
    }
    row = _row(theme={"colors": {"palette": stored}})

    palette = serialize_site_config(row).theme.colors.palette  # type: ignore[union-attr]

    assert palette is not None
    assert (palette.source, palette.background, palette.brand) == ("orion", "#ffffff", "#be123c")


def test_a_stored_palette_missing_a_color_reads_from_the_site_colors() -> None:
    row = _row(theme={"colors": {"palette": {"background": "#ffffff", "source": "human"}}})

    palette = serialize_site_config(row).theme.colors.palette  # type: ignore[union-attr]

    assert palette is not None
    assert palette.source == "site_colors"


def test_the_menu_line_color_is_read_as_stored() -> None:
    row = _row(theme={"colors": {"header": {"bg": "#f8f2e7", "accent": "#9bbf2a"}}})

    header = serialize_site_config(row).theme.colors.header  # type: ignore[union-attr]

    assert header is not None and header.accent == "#9bbf2a"


def test_a_site_without_a_menu_line_color_leaves_it_empty() -> None:
    header = serialize_site_config(_row(theme={})).theme.colors.header  # type: ignore[union-attr]

    assert header is not None and header.accent is None
