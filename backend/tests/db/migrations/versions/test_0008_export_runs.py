from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core import config
from app.db import engine
from app.db.migrate import MIGRATIONS_DIR

REVISION = "0008"
RUNS = [
    {"id": "export-old", "created_at": "2025-01-01T00:00:00Z", "status": "complete", "stage": "old"},
    {
        "id": "export-new",
        "created_at": "2026-10-12T20:17:14.123456Z",
        "status": "repo_shaped",
        "stage": "github_publish_not_implemented",
        "settings": {"base_path": "/", "public_site_url": "https://example.test"},
        "warnings": [],
        "errors": [],
        "output_path": "/data/exports/export-new",
    },
]


def _alembic(alembic_command: Any, revision: str) -> None:
    cfg = Config()
    cfg.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        cfg.attributes["connection"] = connection
        alembic_command(cfg, revision)


def _rows(sql: str) -> list[Any]:
    with engine.connect() as connection:
        return list(connection.execute(text(sql)).all())


@pytest.fixture
def runs_path() -> Iterator[Path]:
    path = config.DATA_DIR / "exports" / "runs.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    yield path
    path.unlink(missing_ok=True)


def _at_0007_with_site_1() -> None:
    _alembic(command.downgrade, "0007")
    with engine.begin() as connection:
        connection.execute(text(
            "insert into sites (id, public_id, slug, name, created_at, updated_at) "
            "values (1, '11111111-2222-3333-4444-555555555555', 'wendy', 'Wendy', '2026-01-01', '2026-01-01')"
        ))


def test_upgrade_imports_runs_json_as_site_1_history(fresh_db: None, runs_path: Path) -> None:
    _at_0007_with_site_1()
    runs_path.write_text(json.dumps(RUNS))

    _alembic(command.upgrade, REVISION)

    rows = _rows("select id, site_id, status, output_path from export_runs order by created_at")
    assert rows == [("export-old", 1, "complete", None), ("export-new", 1, "repo_shaped", "/data/exports/export-new")]
    assert json.loads(runs_path.read_text()) == RUNS  # kept as a backup


def test_corrupt_runs_json_is_left_untouched_and_not_imported(fresh_db: None, runs_path: Path) -> None:
    _at_0007_with_site_1()
    runs_path.write_bytes(b"{ not json")
    before = runs_path.stat()

    _alembic(command.upgrade, REVISION)

    assert _rows("select id from export_runs") == []
    assert runs_path.read_bytes() == b"{ not json"
    assert runs_path.stat().st_mtime_ns == before.st_mtime_ns


def test_invalid_records_are_skipped(fresh_db: None, runs_path: Path) -> None:
    _at_0007_with_site_1()
    runs_path.write_text(json.dumps([{"id": "no-date", "status": "x", "stage": "y"}, RUNS[0], "not-a-record"]))

    _alembic(command.upgrade, REVISION)

    assert _rows("select id from export_runs") == [("export-old",)]


def test_downgrade_merges_later_runs_back_into_runs_json(fresh_db: None, runs_path: Path) -> None:
    _at_0007_with_site_1()
    runs_path.write_text(json.dumps(RUNS[:1]))
    _alembic(command.upgrade, REVISION)
    with engine.begin() as connection:
        connection.execute(text(
            "insert into export_runs (id, site_id, created_at, status, stage, settings_json, warnings_json, errors_json) "
            "values ('export-later', 1, '2026-11-01 10:00:00.000000', 'repo_shaped', 'built', '{}', '[]', '[]')"
        ))

    _alembic(command.downgrade, "0007")

    ids = [run["id"] for run in json.loads(runs_path.read_text())]
    assert ids == ["export-old", "export-later"]
