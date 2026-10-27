from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.core import logging as runtime_logging
from app.services.sites.context import use_site


@pytest.fixture
def log_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(runtime_logging, "RUNTIME_LOG_ROOT", tmp_path)
    return tmp_path


def _write() -> None:
    runtime_logging.append_orion_runtime_event(
        domain="site_profile",
        flow="setup",
        step="decide",
        layer="endpoint",
        event_type="orion.decision",
        input_data={"message": "We are a bakery"},
        output_data={},
    )


def test_each_sites_orion_log_is_kept_apart(log_root: Path) -> None:
    with use_site(7):
        _write()
    with use_site(8):
        _write()

    files = sorted(path.relative_to(log_root).parts[:3] for path in log_root.rglob("*.jsonl"))
    assert files == [("orion", "sites", "7"), ("orion", "sites", "8")]
    for site_id in (7, 8):
        (log_file,) = (log_root / "orion" / "sites" / str(site_id)).rglob("*.jsonl")
        assert json.loads(log_file.read_text().splitlines()[0])["site_id"] == site_id


def test_an_event_outside_a_site_goes_to_its_own_folder(log_root: Path) -> None:
    _write()

    (log_file,) = log_root.rglob("*.jsonl")
    assert log_file.relative_to(log_root).parts[:3] == ("orion", "sites", "none")
    assert json.loads(log_file.read_text())["site_id"] is None


def test_tests_never_write_to_the_repositorys_logs() -> None:
    assert "fabermax-cms-tests-" in str(runtime_logging.RUNTIME_LOG_ROOT)
