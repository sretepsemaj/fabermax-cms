from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from app.models import SiteConfig
from app.schemas.site_config import (
    PALETTE_COLOR_KEYS,
    THEME_SCALE_CHOICES,
    SiteConfigRead,
    SiteIdentityRead,
    SiteSeoDefaults,
    SiteThemeRead,
)
from app.schemas.story_colors import story_color_list
from app.services.site_config._defaults import default_site_config
from app.services.site_config.palette import (
    palette_from_site_colors,
    site_colors_from_palette,
    worked_out_colors,
)
from app.services.site_config.palette.contrast import normalize_hex


def _object(value: Any, fallback: dict[str, Any]) -> dict[str, Any]:
    return value if isinstance(value, dict) else fallback


def _string(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _pick_keys(value: dict[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
    return {key: value.get(key) for key in keys}


def _stored_palette(raw: Any) -> dict[str, Any] | None:
    """A stored palette with all seven colors as hex codes, else None (read from the
    site's colors instead). One with source "site_colors" is never kept."""
    palette = _object(raw, {})
    source = _string(palette.get("source")) or "human"
    if source not in ("human", "ready", "orion", "old_site"):
        return None
    colors = {key: normalize_hex(palette.get(key)) for key in PALETTE_COLOR_KEYS}
    if any(value is None for value in colors.values()):
        return None
    return {**colors, "source": source, "ready_key": _string(palette.get("ready_key")) if source == "ready" else None}


LogoMediaResolver = Callable[[str], Mapping[str, Any] | None]


def _resolve_identity_payload(
    identity_data: dict[str, Any],
    *,
    logo_media_resolver: LogoMediaResolver | None = None,
) -> dict[str, Any]:
    """Stored identity plus the logo paths of its media key, never stored paths."""
    logo_media_key = _string(identity_data.get("logo_media_key"))
    logo_path: str | None = None
    logo_thumb_path: str | None = None

    if logo_media_key and logo_media_resolver is not None:
        media = logo_media_resolver(logo_media_key)
        if media is not None:
            logo_path = _string(media.get("file_path"))
            logo_thumb_path = _string(media.get("thumb_path"))

    return {
        "site_name": identity_data.get("site_name", "My Site"),
        "page_design": (
            identity_data.get("page_design")
            if identity_data.get("page_design") in ("classic", "picture_first")
            else "classic"
        ),
        "look": "own" if identity_data.get("look") == "own" else "picture_first",
        "tagline": _string(identity_data.get("tagline")) or None,
        "logo_media_key": identity_data.get("logo_media_key"),
        "logo_alt_text": identity_data.get("logo_alt_text"),
        "logo_path": logo_path,
        "logo_thumb_path": logo_thumb_path,
    }


def normalize_theme_payload(
    theme_data: dict[str, Any] | None,
    *,
    defaults_theme: dict[str, Any],
) -> dict[str, Any]:
    """The nested theme with every missing value filled from the defaults."""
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
    default_scale = _object(defaults_theme.get("scale"), {})

    raw_fonts = _object(raw_theme.get("fonts"), empty)
    raw_colors = _object(raw_theme.get("colors"), empty)
    raw_page = _object(raw_colors.get("page"), empty)
    raw_header = _object(raw_colors.get("header"), empty)
    raw_footer = _object(raw_colors.get("footer"), empty)
    raw_button = _object(raw_colors.get("button"), empty)
    raw_layout = _object(raw_theme.get("layout"), empty)
    raw_radius = _object(raw_theme.get("radius"), empty)
    raw_scale = _object(raw_theme.get("scale"), empty)

    def pick(raw: dict[str, Any], default: dict[str, Any], key: str) -> str | None:
        return _string(raw.get(key)) or _string(default.get(key))

    page = {key: pick(raw_page, default_page, key) for key in ("bg", "panel", "text", "text_muted", "border")}
    header = {
        "bg": pick(raw_header, default_header, "bg") or page["bg"],
        "text": pick(raw_header, default_header, "text") or page["text"],
        "border": pick(raw_header, default_header, "border") or page["border"],
        "accent": _string(raw_header.get("accent")),
    }
    footer = {
        "bg": pick(raw_footer, default_footer, "bg") or page["panel"],
        "text": pick(raw_footer, default_footer, "text") or page["text"],
        "border": pick(raw_footer, default_footer, "border") or page["border"],
    }

    button = {key: pick(raw_button, default_button, key) for key in ("bg", "bg_hover", "text", "text_hover")}
    palette = _stored_palette(raw_colors.get("palette"))
    if palette is not None:
        # A stored palette sets the page and button colors; anything sent for them is replaced.
        from_palette = site_colors_from_palette(palette)
        page, button = from_palette["page"], from_palette["button"]

    # Malformed historical dot lists do not prevent reading or editing the site.
    story_colors = {}
    if "story_words_colors" in raw_theme:
        try:
            story_colors["story_words_colors"] = story_color_list(raw_theme["story_words_colors"])
        except ValueError:
            pass
    return {
        **story_colors,
        "preset_key": _string(raw_theme.get("preset_key")),
        "fonts": {
            "primary": pick(raw_fonts, default_fonts, "primary"),
            # Brand, nav and heading fonts are optional: empty means "use the primary font".
            "brand": _string(raw_fonts.get("brand")),
            "nav": _string(raw_fonts.get("nav")),
            "heading": _string(raw_fonts.get("heading")),
        },
        "colors": {
            "page": page,
            "header": header,
            "footer": footer,
            "button": button,
            "palette": palette,
        },
        "layout": {key: pick(raw_layout, default_layout, key) for key in ("container_width", "content_width")},
        "radius": {key: pick(raw_radius, default_radius, key) for key in ("card", "button", "input")},
        # A stored value that is not one of the choices reads as the default.
        "scale": {
            key: value if (value := _string(raw_scale.get(key))) in choices else _string(default_scale.get(key))
            for key, choices in THEME_SCALE_CHOICES.items()
        },
    }


def _theme_read(theme: dict[str, Any]) -> SiteThemeRead:
    """The normalized theme, with its palette (stored, or read from the site's colors)
    and the palette's worked-out colors."""
    colors = theme["colors"]
    palette = colors["palette"] or palette_from_site_colors(colors)
    return SiteThemeRead.model_validate({
        **theme,
        "colors": {**colors, "palette": {**palette, "worked_out": worked_out_colors(palette)}},
    })


def serialize_site_config(
    row: SiteConfig,
    *,
    logo_media_resolver: LogoMediaResolver | None = None,
) -> SiteConfigRead:
    defaults = default_site_config()

    return SiteConfigRead(
        id=row.id,
        identity=SiteIdentityRead.model_validate(
            _resolve_identity_payload(
                _object(row.identity_json, defaults["identity"]),
                logo_media_resolver=logo_media_resolver,
            )
        ),
        theme=_theme_read(normalize_theme_payload(row.theme_json, defaults_theme=defaults["theme"])),
        seo_defaults=SiteSeoDefaults.model_validate(
            _pick_keys(_object(row.seo_defaults_json, defaults["seo_defaults"]), ("title", "description"))
        ),
        updated_at=row.updated_at,
    )
