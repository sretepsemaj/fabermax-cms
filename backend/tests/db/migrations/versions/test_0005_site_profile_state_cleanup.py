from __future__ import annotations

from typing import Any

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text

from app.db import engine
from app.db.migrate import MIGRATIONS_DIR

REVISION = "0005"

# Every NOT NULL column of site_profiles before revision 0005.
_ROW_DEFAULTS = {
    "profile_key": "general_website",
    "profile_version": "1",
    "label": "General Website",
    "description": "General website setup.",
    "media_vocabulary_json": "{}",
    "localization_json": "{}",
    "template_defaults_json": "{}",
    "setup_questions_json": "[]",
    "agent_notes": "",
    "metadata_json": "{}",
    "created_at": "2026-01-01 00:00:00",
    "updated_at": "2026-01-01 00:00:00",
}


def _alembic(alembic_command: Any, revision: str) -> None:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        alembic_command(config, revision)


def _insert(id_: int, status: str, is_active: bool) -> None:
    row = {**_ROW_DEFAULTS, "id": id_, "status": status, "is_active": is_active}
    columns = ", ".join(row)
    values = ", ".join(f":{key}" for key in row)
    with engine.begin() as connection:
        connection.execute(text(f"insert into site_profiles ({columns}) values ({values})"), row)


def _rows(*columns: str) -> dict[int, tuple[Any, ...]]:
    with engine.connect() as connection:
        result = connection.execute(text(f"select id, {', '.join(columns)} from site_profiles"))
        return {row[0]: tuple(row[1:]) for row in result}


def _columns() -> set[str]:
    return {column["name"] for column in inspect(engine).get_columns("site_profiles")}


def test_upgrade_keeps_one_state_field(fresh_db: None) -> None:
    _alembic(command.downgrade, f"{REVISION}-1")
    _insert(1, "active", False)
    _insert(2, "banana", True)
    _insert(3, "draft", True)
    _insert(4, "active", True)

    _alembic(command.upgrade, REVISION)

    assert "is_active" not in _columns()
    assert _rows("status") == {1: ("draft",), 2: ("active",), 3: ("draft",), 4: ("active",)}


def test_downgrade_restores_is_active_from_status(fresh_db: None) -> None:
    _alembic(command.downgrade, f"{REVISION}-1")
    _insert(1, "draft", True)
    _insert(2, "active", True)
    _alembic(command.upgrade, REVISION)

    _alembic(command.downgrade, f"{REVISION}-1")

    assert _rows("status", "is_active") == {1: ("draft", 0), 2: ("active", 1)}
