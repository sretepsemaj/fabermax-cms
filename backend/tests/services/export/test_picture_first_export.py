from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app.schemas.export import ExportSettings
from app.services.export import builder
from app.services.export.media import iter_media_urls
from app.services.export.repo import shape_static_export_repo
from tests.services.export.picture_first_fixture import (
    ROOT,
    seed_media,
    snapshot,
    write_snapshot,
)

SETTINGS = ExportSettings(public_site_url="https://static.example", base_path="/folio")


def prepare(monkeypatch, tmp_path, data):
    media = tmp_path / "media"
    seed_media(data, media)
    monkeypatch.setattr(builder, "MEDIA_DIR", media)
    monkeypatch.setattr(builder, "build_export_snapshot_db", lambda db: data)
    workspace = tmp_path / "workspace"
    monkeypatch.setattr(builder, "export_workspace_path", lambda db, run_id: workspace)
    return workspace


def test_two_named_drawing_issues_prevent_astro_shaping_and_publish(db, monkeypatch, tmp_path):
    workspace = prepare(monkeypatch, tmp_path, snapshot(broken=True))
    actual = subprocess.run

    def child(argv, **kwargs):
        assert "build" not in argv
        assert kwargs["timeout"]
        return actual(argv, **kwargs)

    monkeypatch.setattr(builder.subprocess, "run", child)
    monkeypatch.setattr(builder, "shape_static_export_repo", lambda **kwargs: pytest.fail("must not shape"))
    run = builder.create_static_build_placeholder_db(db, settings=SETTINGS)
    assert run.status == "failed"
    assert {issue.location for issue in run.errors} == {"/about", "/contact"}
    for issue in run.errors:
        assert issue.code == "picture_first_page"
        assert issue.details["reasonCode"] in {"too_many_pictures", "unsupported_section"}
        assert issue.details["technicalMessage"] and issue.details["sectionId"]
        assert issue.details["sectionPosition"] >= 1
        assert "Remove" in issue.message and "slot_section" not in issue.message
    assert (workspace / "snapshot/site.json").is_file()
    assert not (workspace / "dist").exists() and not (workspace / "repo").exists()


ISSUE = {"code": "picture_first_page", "severity": "error", "location": "/contact",
         "message": "Section 2 has a missing or unusable photo. Choose or replace the photo.",
         "details": {"sectionPosition": 2, "sectionId": "saved-section", "reasonCode": "missing_photo", "technicalMessage": "missing photo"}}


@pytest.mark.parametrize("failure", ["structured", "malformed-marker", "timeout", "process-exception"])
def test_build_failure_protocol_and_cleanup_after_successful_check(db, monkeypatch, tmp_path, failure):
    workspace = prepare(monkeypatch, tmp_path, snapshot())
    previous = tmp_path / "previous/repo/index.html"
    previous.parent.mkdir(parents=True); previous.write_text("keep previous export")
    actual = subprocess.run
    sources = []

    def child(argv, **kwargs):
        if "build" not in argv:
            return actual(argv, **kwargs)
        sources.append(Path(kwargs["env"]["CMS_EXPORT_SRC_DIR"]))
        for name in ("dist", "repo"):
            path = workspace / name
            path.mkdir(parents=True, exist_ok=True); (path / "index.html").write_text("partial")
        if failure == "timeout":
            raise subprocess.TimeoutExpired(argv, kwargs["timeout"])
        if failure == "process-exception":
            raise OSError("could not spawn")
        payload = json.dumps(ISSUE) if failure == "structured" else '{"code":"invalid"}'
        return subprocess.CompletedProcess(argv, 1, "", "PICTURE_FIRST_EXPORT_ISSUE " + payload + "\n" + "compiler context\n" * 700)

    monkeypatch.setattr(builder.subprocess, "run", child)
    monkeypatch.setattr(builder, "shape_static_export_repo", lambda **kwargs: pytest.fail("must not shape"))
    run = builder.create_static_build_placeholder_db(db, settings=SETTINGS)
    assert run.status == "failed"
    if failure == "structured":
        assert [issue.model_dump() for issue in run.errors] == [ISSUE]
    else:
        assert run.errors[0].code == "EXPORT_STATIC_BUILD_FAILED"
    assert sources and all(not path.exists() for path in sources)
    assert not (workspace / "dist").exists() and not (workspace / "repo").exists()
    assert previous.read_text() == "keep previous export"


@pytest.mark.parametrize("output,returncode", [('{}', 0), ('not json', 0), ('{"issues":{}}', 0), ('{"issues":[{}]}', 0), ('{"issues":[]}', 1)])
def test_checker_malformed_protocol_or_process_failure_never_builds(db, monkeypatch, tmp_path, output, returncode):
    workspace = prepare(monkeypatch, tmp_path, snapshot())

    def child(argv, **kwargs):
        assert "build" not in argv
        return subprocess.CompletedProcess(argv, returncode, output, "checker failed")

    monkeypatch.setattr(builder.subprocess, "run", child)
    monkeypatch.setattr(builder, "shape_static_export_repo", lambda **kwargs: pytest.fail("must not shape"))
    run = builder.create_static_build_placeholder_db(db, settings=SETTINGS)
    assert run.status == "failed" and run.errors
    assert not (workspace / "dist").exists() and not (workspace / "repo").exists()


@pytest.mark.parametrize("design,demo", [("classic", False), (None, False), ("picture_first", True)])
def test_classic_missing_and_demo_exclude_checker(tmp_path, monkeypatch, design, demo):
    data = snapshot(broken=True, design=design)
    if design is None:
        del data["site_config"]["identity"]["page_design"]
    workspace = tmp_path / "workspace"
    write_snapshot(data, workspace / "snapshot")
    calls = []

    def child(argv, **kwargs):
        calls.append(argv)
        assert "build" in argv
        assert not (Path(kwargs["env"]["CMS_EXPORT_SRC_DIR"]) / "pages/404.astro").exists()
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(builder.subprocess, "run", child)
    public_site_url = "http://127.0.0.1" if demo else SETTINGS.public_site_url
    assert public_site_url is not None
    builder.build_static_astro_export(snapshot_dir=workspace / "snapshot", public_dir=workspace / "public",
                                     dist_dir=workspace / "dist", workspace=workspace, public_site_url=public_site_url,
                                     base_path="/folio", local_demo=demo)
    assert len(calls) == 1


def test_real_picture_first_export_final_not_found_and_offline_browser(db, tmp_path, monkeypatch):
    data = snapshot()
    workspace = prepare(monkeypatch, tmp_path, data)
    frontend = tmp_path / "frontend"
    shutil.copytree(ROOT / "frontend/src", frontend / "src")
    for name in ("astro.config.mjs", "package.json", "tsconfig.json"):
        shutil.copyfile(ROOT / "frontend" / name, frontend / name)
    (frontend / "test.config.mjs").write_text("import config from './astro.config.mjs'; export default {...config, vite:{...config.vite,cacheDir:process.env.VITE_CACHE_DIR}};")
    monkeypatch.setattr(builder, "FRONTEND_ROOT", frontend)
    monkeypatch.setenv("ASTRO_TELEMETRY_DISABLED", "1")
    monkeypatch.setenv("VITE_CACHE_DIR", str(tmp_path / "vite"))
    monkeypatch.setenv("HOME", str(tmp_path))
    actual = subprocess.run

    def child(argv, **kwargs):
        if "build" in argv:
            argv = ["node", "/node_modules/astro/astro.js", "build", "--config", "./test.config.mjs"]
        return actual(argv, **kwargs)

    monkeypatch.setattr(builder.subprocess, "run", child)
    run = builder.create_static_build_placeholder_db(db, settings=SETTINGS)
    assert run.status == "repo_shaped", run.model_dump()
    repo = workspace / "repo"
    not_found = (repo / "404.html").read_text()
    assert 'class="s-head"' in not_found and 'class="s-foot"' in not_found
    assert "Page not found" in not_found and 'href="/folio/"' in not_found
    assert "location.replace" not in not_found and 'http-equiv="refresh"' not in not_found
    paths = list(dict.fromkeys([p["path"] for p in data["pages"]] + [f"/{m['collection']}/{m['category']}/{m['slug']}" for m in data["media"] if m.get("media_type") == "image" and m.get("media_role") == "media_image" and m.get("collection") and m.get("category") and m.get("slug")]))
    # DES-GAL-3: the real stager must build grids, not merely precheck them.
    galleries = [p for p in data["pages"] if p["published"] and p["template"] == "media"
                 and len(p["path"].strip("/").split("/")) == 2
                 and any(f"/{m.get('collection')}/{m.get('category')}" == p["path"]
                         and m.get("media_role") == "media_image" and m.get("slug") for m in data["media"])]
    assert galleries
    paths.extend(p["path"] + "/all" for p in galleries)
    for gallery in galleries:
        grid = (repo / gallery["path"].strip("/") / "all/index.html").read_text()
        assert " — all pictures | " in grid and 'class="g-all"' in grid
        assert f'href="/folio{gallery["path"]}" aria-label="Back to the gallery"' in grid
        assert f'https://static.example/folio{gallery["path"]}/all' in grid
        assert "<script" not in grid and "data-gallery-track" not in grid
    for path in paths:
        html = (repo / path.strip("/") / "index.html").read_text()
        assert 'class="s-head"' in html or 'class="h-head"' in html
        assert "fm-admin-bar" not in html and "data-slot-section=" not in html
    for url in iter_media_urls(data):
        assert (repo / url.lstrip("/")).is_file()
    result = actual(["node", "--test", "tests/features/export/static-browser.test.mjs"], cwd=ROOT / "frontend",
                    env={**os.environ, "PICTURE_FIRST_TEST_REPO": str(repo), "PICTURE_FIRST_TEST_PATHS": json.dumps(paths)},
                    text=True, capture_output=True, timeout=90, check=False)
    assert result.returncode == 0, result.stdout + result.stderr

    # Classic still receives the existing Home redirect, using the same built files.
    data["site_config"]["identity"]["page_design"] = "classic"
    write_snapshot(data, workspace / "snapshot")
    classic_repo = shape_static_export_repo(workspace=workspace, run_id="controlled-classic")
    assert "location.replace" in (classic_repo / "404.html").read_text()


@pytest.mark.parametrize("design,demo", [("classic", False), ("picture_first", True)])
def test_real_classic_and_demo_documents_match_base_null_gate(tmp_path, monkeypatch, design, demo):
    """Same input, base staging/null gate, asset references compared by contents."""
    frontend = tmp_path / "frontend"
    shutil.copytree(ROOT / "frontend/src", frontend / "src")
    for name in ("astro.config.mjs", "package.json", "tsconfig.json"):
        shutil.copyfile(ROOT / "frontend" / name, frontend / name)
    (frontend / "test.config.mjs").write_text("import config from './astro.config.mjs'; export default {...config, vite:{...config.vite,cacheDir:process.env.VITE_CACHE_DIR}};")
    monkeypatch.setattr(builder, "FRONTEND_ROOT", frontend)
    monkeypatch.setenv("ASTRO_TELEMETRY_DISABLED", "1")
    monkeypatch.setenv("VITE_CACHE_DIR", str(tmp_path / "vite"))
    monkeypatch.setenv("HOME", str(tmp_path))
    data = snapshot(design=design)
    data["pages"] = [page for page in data["pages"] if page["path"] in {"/", "/about"}]
    data["media"] = []
    workspace = tmp_path / "workspace"
    origin = "http://127.0.0.1" if demo else "https://static.example"
    write_snapshot(data, workspace / "snapshot", site_url=origin)
    actual = subprocess.run

    def child(argv, **kwargs):
        assert "build" in argv, "Classic/demo must not invoke the checker"
        return actual(["node", "/node_modules/astro/astro.js", "build", "--config", "./test.config.mjs"], **kwargs)

    monkeypatch.setattr(builder.subprocess, "run", child)
    prepare_source = builder.prepare_static_export_src

    def base_source(workspace):
        source = prepare_source(workspace)
        (source / "features/pages/public/pictureFirst.ts").write_text(
            "export function decodedSitePath(path: string): string {try{return decodeURIComponent(path)}catch{return path}}\n"
            "export async function pictureFirstResponse(..._args: unknown[]): Promise<Response|null> {return null}\n")
        for name in ("404.astro", "404.ts", "404.js"):
            (source / "pages" / name).unlink(missing_ok=True)
        return source

    def build():
        builder.build_static_astro_export(snapshot_dir=workspace / "snapshot", public_dir=workspace / "public",
                                         dist_dir=workspace / "dist", workspace=workspace, public_site_url=origin,
                                         base_path="/folio", local_demo=demo)
        documents = {}
        for path in (workspace / "dist").rglob("*.html"):
            def asset(match):
                relative = match.group().removeprefix("/folio/").lstrip("/")
                file = workspace / "dist" / relative
                return "ASSET-CONTENT-" + hashlib.sha256(file.read_bytes()).hexdigest() if file.is_file() else match.group()
            documents[path.relative_to(workspace / "dist").as_posix()] = re.sub(r"(?:/folio)?/_astro/[^\s\"'<>]+", asset, path.read_text())
        return documents

    monkeypatch.setattr(builder, "prepare_static_export_src", base_source)
    expected = build()
    monkeypatch.setattr(builder, "prepare_static_export_src", prepare_source)
    assert build() == expected
    assert not (workspace / "dist/404.html").exists()
