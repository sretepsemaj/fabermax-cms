from __future__ import annotations

import sys

import pytest
from alembic import command

from app.db.init_db import DatabaseNotMigratedError, init_db
from app.db.migrate import _config, current_revision, head_revision, migrate_to_head
from app.db.session import engine
from app.utils.scripts.migrate import main as migrate_main


def _step_back_one_revision() -> str:
    config = _config()
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, "-1")
    previous = current_revision()
    assert previous is not None and previous != head_revision()
    return previous


@pytest.fixture
def no_migrate_on_start(monkeypatch: pytest.MonkeyPatch) -> None:
    # app.db exports the function init_db, which hides the module of that name.
    monkeypatch.setattr(sys.modules["app.db.init_db"], "MIGRATE_ON_START", False)


def test_a_database_at_the_latest_revision_starts(fresh_db: None, no_migrate_on_start: None) -> None:
    init_db()

    assert current_revision() == head_revision()


def test_a_database_behind_the_code_is_refused_unchanged(fresh_db: None, no_migrate_on_start: None) -> None:
    previous = _step_back_one_revision()

    with pytest.raises(DatabaseNotMigratedError, match="migrate.py"):
        init_db()

    assert current_revision() == previous
    migrate_to_head()


def test_migrate_reports_without_apply_and_migrates_with_it(
    fresh_db: None, capsys: pytest.CaptureFixture[str]
) -> None:
    previous = _step_back_one_revision()

    assert migrate_main([]) == 0
    assert current_revision() == previous
    assert "run again with --apply" in capsys.readouterr().out

    assert migrate_main(["--apply"]) == 0
    assert current_revision() == head_revision()
    assert f"Migrated from {previous} to {head_revision()}" in capsys.readouterr().out
