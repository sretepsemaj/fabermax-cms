from __future__ import annotations

import os
from pathlib import Path

import pytest

from app.utils.scripts._env import load_local_env


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # A private copy of the environment, so nothing loaded here reaches other tests.
    environ = {k: v for k, v in os.environ.items() if k not in {"DATABASE_URL", "DATA_DIR", "ADMIN_SESSION_PEPPER"}}
    monkeypatch.setattr(os, "environ", environ)
    (tmp_path / ".env.local").write_text(
        "# local\nDATABASE_URL=postgresql+psycopg:///fabermax_cms\nDATA_DIR=backend/data\n"
        "EMPTY_ONE=\nQUOTED=\"two words\"\n",
        encoding="utf-8",
    )
    (tmp_path / ".env.keys").write_text("export ADMIN_SESSION_PEPPER=secret-pepper\n", encoding="utf-8")
    return tmp_path


def test_scripts_get_the_backends_database_and_keys(root: Path) -> None:
    load_local_env(root)

    assert os.environ["DATABASE_URL"] == "postgresql+psycopg:///fabermax_cms"
    assert os.environ["ADMIN_SESSION_PEPPER"] == "secret-pepper"
    assert os.environ["DATA_DIR"] == str(root / "backend/data")
    assert os.environ["QUOTED"] == "two words"
    assert "EMPTY_ONE" not in os.environ


def test_a_value_set_explicitly_wins(root: Path) -> None:
    os.environ["DATABASE_URL"] = "sqlite:///explicit.db"

    load_local_env(root)

    assert os.environ["DATABASE_URL"] == "sqlite:///explicit.db"
