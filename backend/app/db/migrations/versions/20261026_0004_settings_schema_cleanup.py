"""settings schema cleanup

Revision ID: 0004
Revises: 0002
Create Date: 2026-10-26

Site config drops its compatibility mirrors (schema audit C1-C6). Before the
mirrors go, any value stored only in a mirror is folded into the nested field
it mirrors, so every site renders exactly as before:

- the ten flat theme colours fill theme.colors.page/header/footer/button,
- theme.primary_font fills theme.fonts.primary,
- brand.site_name_font fills theme.fonts.brand, and the brand_json column
  is dropped.

A nested value that is already set always wins, matching how the old
serializer read them. identity.logo_path and logo_thumb_path are now computed
from logo_media_key, so stored copies are dropped once a media key names the
logo.

The data steps are written out here rather than imported from app code, so
this revision keeps working when the services change later.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

log = logging.getLogger("alembic.runtime.migration")

# Flat theme.colors key -> nested (group, key) it mirrored. border_soft was
# the fallback for both the header and the footer border.
FLAT_COLOR_TARGETS: dict[str, list[tuple[str, str]]] = {
    "bg": [("page", "bg")],
    "panel": [("page", "panel")],
    "text": [("page", "text")],
    "text_muted": [("page", "text_muted")],
    "border": [("page", "border")],
    "border_soft": [("header", "border"), ("footer", "border")],
    "button_bg": [("button", "bg")],
    "button_bg_hover": [("button", "bg_hover")],
    "button_text": [("button", "text")],
    "button_text_hover": [("button", "text_hover")],
}
COLOR_GROUPS = ("page", "header", "footer", "button")
LOGO_PATH_KEYS = ("logo_path", "logo_thumb_path")


def _object(value: Any) -> dict[str, Any]:
    return dict(value) if isinstance(value, dict) else {}


def _text(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def fold_theme(theme_json: Any, brand_json: Any) -> dict[str, Any]:
    """The theme with every mirror folded into its nested field, mirrors removed."""
    theme = _object(theme_json)
    fonts = _object(theme.get("fonts"))
    colors = _object(theme.get("colors"))
    groups = {name: _object(colors.get(name)) for name in COLOR_GROUPS}

    for flat_key, targets in FLAT_COLOR_TARGETS.items():
        value = _text(colors.pop(flat_key, None))
        for group, key in targets:
            if value and not _text(groups[group].get(key)):
                groups[group][key] = value

    legacy_fonts = {
        "primary": theme.pop("primary_font", None),
        "brand": _object(brand_json).get("site_name_font"),
    }
    for font_key, legacy in legacy_fonts.items():
        if _text(legacy) and not _text(fonts.get(font_key)):
            fonts[font_key] = _text(legacy)

    if fonts or "fonts" in theme:
        theme["fonts"] = fonts
    if "colors" in theme:
        theme["colors"] = {**colors, **{name: group for name, group in groups.items() if group or name in colors}}
    return theme


def drop_stored_logo_paths(identity_json: Any, media_keys_by_path: dict[str, str]) -> dict[str, Any]:
    """Identity without stored logo paths, which are now read from the media key.

    A logo saved by path alone gets the key of the media row at that path. A
    path that matches no media row is kept, unused, so nothing is lost.
    """
    identity = _object(identity_json)
    if not _text(identity.get("logo_media_key")):
        media_key = media_keys_by_path.get(_text(identity.get("logo_path")) or "")
        if media_key is None:
            return identity
        identity["logo_media_key"] = media_key
    for key in LOGO_PATH_KEYS:
        identity.pop(key, None)
    return identity


def _columns(table: str) -> set[str]:
    inspector = sa.inspect(op.get_bind())
    if table not in inspector.get_table_names():
        return set()
    return {column["name"] for column in inspector.get_columns(table)}


def _site_config_table(*, with_brand: bool) -> sa.Table:
    columns = [
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("identity_json", sa.JSON),
        sa.Column("theme_json", sa.JSON),
    ]
    if with_brand:
        columns.append(sa.Column("brand_json", sa.JSON))
    return sa.Table("site_config", sa.MetaData(), *columns)


def _media_keys_by_path() -> dict[str, str]:
    if not {"file_key", "file_path", "is_deleted"} <= _columns("media"):
        return {}
    rows = op.get_bind().execute(
        sa.text("select file_path, file_key from media where is_deleted = :no and file_path is not null"),
        {"no": False},
    )
    return {str(path): str(key) for path, key in rows}


def _upgrade_site_config() -> None:
    columns = _columns("site_config")
    if not columns:
        return
    has_brand = "brand_json" in columns
    table = _site_config_table(with_brand=has_brand)
    bind = op.get_bind()
    media_keys = _media_keys_by_path()

    for row in bind.execute(sa.select(table)).mappings().all():
        theme = fold_theme(row["theme_json"], row["brand_json"] if has_brand else None)
        identity = drop_stored_logo_paths(row["identity_json"], media_keys)
        if _text(identity.get("logo_path")):
            log.warning(
                "site_config %s: logo_path %r matches no media row; kept, but no longer shown",
                row["id"],
                identity["logo_path"],
            )
        bind.execute(table.update().where(table.c.id == row["id"]).values(theme_json=theme, identity_json=identity))

    if has_brand:
        with op.batch_alter_table("site_config", schema=None) as batch_op:
            batch_op.drop_column("brand_json")


def _downgrade_site_config() -> None:
    columns = _columns("site_config")
    if not columns or "brand_json" in columns:
        return
    with op.batch_alter_table("site_config", schema=None) as batch_op:
        batch_op.add_column(sa.Column("brand_json", sa.JSON(), nullable=False, server_default="{}"))

    # Write the mirrors back from the nested values, as the old code did.
    table = _site_config_table(with_brand=True)
    bind = op.get_bind()
    for row in bind.execute(sa.select(table)).mappings().all():
        theme = _object(row["theme_json"])
        fonts = _object(theme.get("fonts"))
        colors = _object(theme.get("colors"))
        theme["primary_font"] = fonts.get("primary")
        for flat_key, targets in FLAT_COLOR_TARGETS.items():
            group, key = targets[0]
            colors[flat_key] = _object(colors.get(group)).get(key)
        theme["colors"] = colors
        bind.execute(
            table.update()
            .where(table.c.id == row["id"])
            .values(theme_json=theme, brand_json={"site_name_font": fonts.get("brand")})
        )


def upgrade() -> None:
    _upgrade_site_config()


def downgrade() -> None:
    _downgrade_site_config()
