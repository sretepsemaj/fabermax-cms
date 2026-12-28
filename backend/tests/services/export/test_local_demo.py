from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import pytest

from app.services.export import builder
from app.services.export.builder import build_static_astro_export


def test_local_demo_build_rejects_public_origin_before_touching_files(tmp_path: Path) -> None:
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "keep.txt"
    marker.write_text("existing")
    with pytest.raises(ValueError, match="loopback"):
        build_static_astro_export(
            snapshot_dir=tmp_path / "snapshot", public_dir=tmp_path / "public", dist_dir=dist,
            workspace=tmp_path, public_site_url="https://example.com", local_demo=True,
        )
    assert marker.read_text() == "existing"


def test_normal_export_cannot_inherit_demo_mode(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CMS_LOCAL_DEMO", "true")
    source = tmp_path / "source"
    (source / 'pages').mkdir(parents=True)
    (tmp_path / "snapshot").mkdir()
    (tmp_path / "snapshot/site.json").write_text('{"site_config":{"identity":{"page_design":"classic"}}}')
    with (
        patch.object(builder, "check_picture_first"),
        patch.object(builder, "prepare_static_export_src", return_value=source),
        patch.object(builder.subprocess, "run", return_value=CompletedProcess([], 0, "", "")) as run,
    ):
        build_static_astro_export(
            snapshot_dir=tmp_path / "snapshot", public_dir=tmp_path / "public", dist_dir=tmp_path / "dist",
            workspace=tmp_path, public_site_url="https://example.com",
        )
    assert run.call_args.kwargs["env"]["CMS_LOCAL_DEMO"] == "false"
