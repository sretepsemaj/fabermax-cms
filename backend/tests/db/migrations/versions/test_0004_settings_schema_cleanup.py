from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text

from app.db import engine
from app.db.migrate import MIGRATIONS_DIR
from tests.support.db import sqlite_only

pytestmark = sqlite_only

REVISION = "0004"

LEGACY_THEME: dict[str, Any] = {
    "primary_font": "georgia",
    "fonts": {"nav": "inter"},
    "colors": {
        "page": {"bg": "#ffffff"},
        "bg": "#000000",
        "panel": "#f0ece4",
        "text": "#242421",
        "text_muted": "#595850",
        "border": "#d6d0c7",
        "border_soft": "#cccccc",
        "button_bg": "#242421",
        "button_bg_hover": "#414139",
        "button_text": "#faf8f3",
        "button_text_hover": "#fafafa",
    },
}


def _config() -> Config:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    return config


def _migration() -> Any:
    return ScriptDirectory.from_config(_config()).get_revision(REVISION).module


def _alembic(alembic_command: Callable[..., None], revision: str) -> None:
    config = _config()
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        alembic_command(config, revision)


def _downgrade_below_revision() -> None:
    down = ScriptDirectory.from_config(_config()).get_revision(REVISION).down_revision
    assert isinstance(down, str)
    _alembic(command.downgrade, down)


def _site_config_row() -> dict[str, Any]:
    with engine.connect() as connection:
        row = connection.execute(text("select * from site_config where id = 1")).mappings().one()
    return {key: json.loads(value) if key.endswith("_json") else value for key, value in row.items()}


def _insert_legacy_site_config(identity: dict[str, Any]) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                "insert into site_config (id, identity_json, brand_json, theme_json, seo_defaults_json, created_at, updated_at) "
                "values (1, :identity, :brand, :theme, '{}', '2026-01-01', '2026-01-01')"
            ),
            {
                "identity": json.dumps(identity),
                "brand": json.dumps({"site_name_font": "playfair"}),
                "theme": json.dumps(LEGACY_THEME),
            },
        )


def test_fold_theme_fills_missing_nested_values_from_mirrors() -> None:
    theme = _migration().fold_theme(LEGACY_THEME, {"site_name_font": "playfair"})

    assert theme["fonts"] == {"primary": "georgia", "brand": "playfair", "nav": "inter"}
    assert theme["colors"] == {
        "page": {"bg": "#ffffff", "panel": "#f0ece4", "text": "#242421", "text_muted": "#595850", "border": "#d6d0c7"},
        "header": {"border": "#cccccc"},
        "footer": {"border": "#cccccc"},
        "button": {"bg": "#242421", "bg_hover": "#414139", "text": "#faf8f3", "text_hover": "#fafafa"},
    }
    assert "primary_font" not in theme


def test_fold_theme_keeps_nested_values_over_mirrors() -> None:
    nested = {"fonts": {"primary": "inter", "brand": "inter"}, "colors": {"page": {"bg": "#ffffff"}, "bg": "#000000"}}

    theme = _migration().fold_theme({**nested, "primary_font": "georgia"}, {"site_name_font": "playfair"})

    assert theme == {"fonts": {"primary": "inter", "brand": "inter"}, "colors": {"page": {"bg": "#ffffff"}}}


def test_drop_stored_logo_paths_keeps_a_path_with_no_media() -> None:
    identity = {"site_name": "Example", "logo_media_key": None, "logo_path": "/static/logo.svg"}

    assert _migration().drop_stored_logo_paths(identity, {}) == identity


def test_drop_stored_logo_paths_finds_the_media_key_for_a_path() -> None:
    identity = {"site_name": "Example", "logo_path": "/media/logo.webp", "logo_thumb_path": "/media/t.webp"}

    folded = _migration().drop_stored_logo_paths(identity, {"/media/logo.webp": "logo"})

    assert folded == {"site_name": "Example", "logo_media_key": "logo"}


def test_upgrade_folds_stored_mirrors_and_drops_brand_column(fresh_db: None) -> None:
    _downgrade_below_revision()
    _insert_legacy_site_config({"site_name": "Example", "logo_media_key": "logo", "logo_path": "/stale.webp"})

    _alembic(command.upgrade, REVISION)

    row = _site_config_row()
    assert "brand_json" not in row
    assert row["identity_json"] == {"site_name": "Example", "logo_media_key": "logo"}
    assert row["theme_json"]["fonts"] == {"primary": "georgia", "brand": "playfair", "nav": "inter"}
    assert set(row["theme_json"]["colors"]) == {"page", "header", "footer", "button"}


def test_downgrade_restores_brand_column_from_theme_fonts(fresh_db: None) -> None:
    _downgrade_below_revision()
    _insert_legacy_site_config({"site_name": "Example"})
    _alembic(command.upgrade, REVISION)

    _downgrade_below_revision()

    row = _site_config_row()
    assert row["brand_json"] == {"site_name_font": "playfair"}
    assert row["theme_json"]["primary_font"] == "georgia"
    assert row["theme_json"]["colors"]["button_bg"] == "#242421"
    assert "brand_json" in {column["name"] for column in inspect(engine).get_columns("site_config")}


def _column_names(table: str) -> set[str]:
    return {column["name"] for column in inspect(engine).get_columns(table)}


def test_upgrade_drops_unrendered_header_and_footer_columns(fresh_db: None) -> None:
    # Test this revision's schema, whatever later revisions changed.
    _alembic(command.downgrade, REVISION)
    dead = _migration().DEAD_SHELL_COLUMNS

    assert not set(dead["header_nav"]) & _column_names("header_nav")
    assert not set(dead["footer"]) & _column_names("footer")


def test_downgrade_restores_header_and_footer_columns_empty(fresh_db: None) -> None:
    # Test this revision's schema, whatever later revisions changed.
    _alembic(command.downgrade, REVISION)
    with engine.begin() as connection:
        connection.execute(text("insert into footer (id, enabled, layout_preset, content_width, text_direction, show_logo, show_site_name, brand_layout, logo_max_height, show_page_links, show_custom_links, link_layout, show_tagline, show_social_links, show_copyright, show_top_border, border_thickness, content_json, created_at, updated_at) values (1, 1, 'minimal', 'site', 'ltr', 0, 1, 'stacked', 'sm', 1, 0, 'inline', 0, 0, 1, 1, 'thin', '{}', '2026-01-01', '2026-01-01')"))

    _downgrade_below_revision()

    dead = _migration().DEAD_SHELL_COLUMNS
    assert set(dead["header_nav"]) <= _column_names("header_nav")
    assert set(dead["footer"]) <= _column_names("footer")
    with engine.connect() as connection:
        row = connection.execute(text("select background_color, text_color, border_color, layout_preset from footer")).one()
    assert tuple(row) == (None, None, None, "minimal")
