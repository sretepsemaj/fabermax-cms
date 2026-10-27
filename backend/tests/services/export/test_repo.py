from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.services.export.repo import build_repo_manifest, build_repo_readme


def _workspace(tmp_path: Path, site: dict[str, Any]) -> Path:
    snapshot = tmp_path / "snapshot"
    snapshot.mkdir()
    (snapshot / "site.json").write_text(json.dumps(site), encoding="utf-8")
    (snapshot / "manifest.json").write_text(
        json.dumps({"phase": "snapshot", "settings": {"base_path": "/"}}), encoding="utf-8"
    )
    return tmp_path


def test_manifest_names_site_from_site_config(tmp_path: Path) -> None:
    workspace = _workspace(
        tmp_path,
        {
            "site_config": {"identity": {"site_name": "Wendy Foster Creative"}},
            "site_profile": {"profile_key": "general_website", "label": "General Website"},
        },
    )

    manifest = build_repo_manifest(workspace=workspace, run_id="run-1")

    assert manifest["site"] == {"slug": "wendy-foster-creative", "name": "Wendy Foster Creative"}


def test_readme_uses_site_name(tmp_path: Path) -> None:
    workspace = _workspace(tmp_path, {"site_config": {"identity": {"site_name": "Wendy Foster Creative"}}})

    readme = build_repo_readme(build_repo_manifest(workspace=workspace, run_id="run-1"))

    assert "Wendy Foster Creative" in readme


def test_manifest_falls_back_to_site_without_site_name(tmp_path: Path) -> None:
    workspace = _workspace(tmp_path, {"site_config": {"identity": {"site_name": "  "}}})

    manifest = build_repo_manifest(workspace=workspace, run_id="run-1")

    assert manifest["site"] == {"slug": "site", "name": "site"}
