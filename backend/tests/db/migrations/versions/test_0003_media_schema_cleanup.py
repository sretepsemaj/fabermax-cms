from __future__ import annotations

import json
from typing import Any

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text

from app.db import engine
from app.db.migrate import MIGRATIONS_DIR
from tests.support.db import sqlite_only

pytestmark = sqlite_only

REVISION = "0003"


def _alembic(action: Any, target: str) -> None:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        action(config, target)


def _previous_revision() -> str:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    down = ScriptDirectory.from_config(config).get_revision(REVISION).down_revision
    assert isinstance(down, str)
    return down


def _insert_legacy_row(file_key: str, **values: Any) -> None:
    row: dict[str, Any] = {
        "file_key": file_key,
        "media_type": "image",
        "media_role": "media_image",
        "status": "draft",
        "is_featured": False,
        "file_path": f"/media/images/library/webp/{file_key}.webp",
        "slug": file_key,
        "title": file_key,
        "description": "",
        "alt_text": "",
        "caption": "",
        "tags_json": "[]",
        "sort_order": 0,
        "materials_json": "[]",
        "is_deleted": False,
        "metadata_json": "{}",
        "created_at": "2026-01-01 00:00:00",
        "updated_at": "2026-01-01 00:00:00",
    }
    row.update(values)
    columns = ", ".join(row)
    params = ", ".join(f":{name}" for name in row)
    with engine.begin() as connection:
        connection.execute(text(f"insert into media ({columns}) values ({params})"), row)


def _migrated_rows() -> dict[str, dict[str, Any]]:
    _alembic(command.upgrade, REVISION)
    with engine.connect() as connection:
        rows = connection.execute(
            text(
                "select file_key, collection, category, tags_json, materials_json,"
                " detail_display_preset from media"
            )
        ).mappings()
        return {row["file_key"]: dict(row) for row in rows}


def _at_previous_revision() -> None:
    _alembic(command.downgrade, _previous_revision())


def test_tags_and_materials_become_json_lists(fresh_db: None) -> None:
    _at_previous_revision()
    _insert_legacy_row("listed", tags_json='["a", " b ", ""]', materials_json='["Mixed Media"]')
    _insert_legacy_row("broken", tags_json="not json", materials_json='{"a": 1}')

    rows = _migrated_rows()

    assert json.loads(rows["listed"]["tags_json"]) == ["a", "b"]
    assert json.loads(rows["listed"]["materials_json"]) == ["Mixed Media"]
    assert json.loads(rows["broken"]["tags_json"]) == []
    assert json.loads(rows["broken"]["materials_json"]) == []


def test_detail_display_preset_moves_to_its_own_column(fresh_db: None) -> None:
    _at_previous_revision()
    _insert_legacy_row("vertical", metadata_json='{"detail_display_preset": "Vertical"}')
    _insert_legacy_row("horizontal", metadata_json='{"detail_display_preset": "horizontal"}')
    _insert_legacy_row("unknown", metadata_json='{"detail_display_preset": "wide"}')
    _insert_legacy_row("empty", metadata_json="{}")
    _insert_legacy_row("broken", metadata_json="not json")

    rows = _migrated_rows()

    presets = {key: row["detail_display_preset"] for key, row in rows.items()}
    assert presets == {
        "vertical": "vertical",
        "horizontal": "horizontal",
        "unknown": "square",
        "empty": "square",
        "broken": "square",
    }


def test_general_collection_becomes_null_unless_publicly_routed(fresh_db: None) -> None:
    _at_previous_revision()
    _insert_legacy_row("draft", collection="general", category="general")
    _insert_legacy_row(
        "deleted", collection="general", category="general", status="published", is_deleted=True
    )
    _insert_legacy_row("public", collection="general", category="general", status="published")
    _insert_legacy_row("named", collection="prints", category="birds")

    rows = _migrated_rows()

    places = {key: (row["collection"], row["category"]) for key, row in rows.items()}
    assert places == {
        "draft": (None, None),
        "deleted": (None, None),
        "public": ("general", "general"),
        "named": ("prints", "birds"),
    }


def test_downgrade_restores_metadata_json(fresh_db: None) -> None:
    _at_previous_revision()
    _insert_legacy_row("vertical", metadata_json='{"detail_display_preset": "vertical"}')
    _alembic(command.upgrade, REVISION)

    _at_previous_revision()

    with engine.connect() as connection:
        metadata = connection.execute(text("select metadata_json from media")).scalar_one()
    assert json.loads(metadata) == {"detail_display_preset": "vertical"}
