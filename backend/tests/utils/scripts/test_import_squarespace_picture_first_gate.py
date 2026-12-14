"""Real subprocess drawing, reserved file identities, and refusal before any write."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from sqlalchemy import select

from app.models import CmsPage, Media, SiteConfig
from app.schemas.media import MediaUploadFields
from app.services.export import picture_first as checker
from app.services.media.images.uploads import process_upload_db
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import png_bytes
from tests.support.helpers.site_import_gate import exact_state, gate_setup
from tests.support.helpers.site_import_saved import deny_network, snapshot


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def report(runs):
    assert (runs[-1] / "plan.json").is_file()
    return json.loads((runs[-1] / "picture-first-check.json").read_text())["issues"]


@pytest.mark.parametrize("source", ["live", "saved"])
def test_real_gate_saves_the_checked_snapshot_and_reuses_acquisition(db, tmp_path, monkeypatch, capsys, source):
    site, args, runs, fetchers = gate_setup(db, tmp_path, monkeypatch, source)
    before = exact_state(db, site)
    source_before = snapshot(tmp_path / "source") if source == "saved" else None
    actual = checker.subprocess.run
    seen = []

    def child(argv, **kwargs):
        assert exact_state(db, site) == before
        assert kwargs["timeout"] == 30 and argv[-1] == "--include-html"
        directory = Path(argv[-2])
        data = {name: json.loads((directory / (name + ".json")).read_text()) for name in ("site", "pages", "media")}
        result = actual(argv, **kwargs)
        assert result.returncode == 0, result.stderr
        html = json.loads(result.stdout)
        assert html["issues"] == []
        # DES-GAL-3 adds grids to the shared checker, without changing the fourteen
        # original pages/pictures or the importer's checked identities.
        galleries = {f"/{m['collection']}/{m['category']}" for m in data["media"]["items"]
                     if m.get("media_type") == "image" and m.get("media_role") == "media_image"
                     and m.get("collection") and m.get("category") and m.get("slug")}
        grids = {p["path"] + "/all" for p in data["pages"]["items"]
                 if p["published"] and p["template"] == "media" and p["path"] in galleries}
        assert grids and grids <= html["routes"].keys()
        assert len(html["routes"].keys() - grids) == 14
        for path in grids:
            assert 'class="g-all"' in html["routes"][path]
        assert "First paragraph in order." in html["routes"]["/about"]
        seen.append(data)
        return result

    monkeypatch.setattr(checker.subprocess, "run", child)
    assert cli.main(args + ["--apply"]) == 0
    assert report(runs) == [] and seen
    db.expire_all()
    stored = {m.file_path: m for m in db.scalars(select(Media).where(Media.site_id == site.id))}
    for media in seen[0]["media"]["items"]:
        row = stored[media["file_path"]]
        assert media["slug"] == row.slug
        assert (media["width"], media["height"]) == (row.width, row.height) == (8, 8)
        for key in ("title", "description", "alt_text", "collection", "category", "price", "size"):
            assert media[key] == getattr(row, key)
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    assert set(pages) == {p["path"] for p in seen[0]["pages"]["items"]}
    assert seen[0]["site"]["site_config"]["identity"]["page_design"] == "picture_first"
    if source_before is not None:
        assert snapshot(tmp_path / "source") == source_before
    else:
        assert len(fetchers) == 1 and len(fetchers[0].files) == len(set(fetchers[0].files)) == 20
    assert "applying is allowed" in capsys.readouterr().out


@pytest.mark.parametrize("source", ["live", "saved"])
def test_all_bad_pages_and_lost_paragraphs_refuse_before_apply_fresh_replace_and_preview(db, tmp_path, monkeypatch, capsys, source):
    site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, source)
    assert cli.main(args + ["--apply"]) == 0
    capsys.readouterr()
    before = exact_state(db, site)
    original = cli.build_picture_first_spec
    lost = "The violet horizon must survive this import."

    def broken(*args, **kwargs):
        spec = original(*args, **kwargs)
        about = next(p for p in spec.pages if p.path == "/about")
        about.content["sections"][0]["content"]["values"]["unrendered_paragraph"] = lost
        contact = next(p for p in spec.pages if p.path == "/contact")
        contact.content["sections"].append({"id": "undrawable-part", "type": "slot_section",
                                            "layout": "slot_section.hero", "content": {"values": {"title": "Unsupported"}}})
        return spec

    monkeypatch.setattr(cli, "build_picture_first_spec", broken)
    for name in ("clear_site_content_db", "apply_spec", "save_redirects", "stage_design_db"):
        monkeypatch.setattr(cli, name, lambda *a, **kw: pytest.fail("destructive command ran before check"))
    actual = checker.subprocess.run
    calls = []

    def child(argv, **kwargs):
        assert exact_state(db, site) == before
        calls.append(argv)
        return actual(argv, **kwargs)

    monkeypatch.setattr(checker.subprocess, "run", child)
    signatures = []
    for options in (["--apply"], ["--apply", "--fresh"], ["--apply", "--replace"], []):
        assert cli.main(args + options) == (1 if options else 0)
        issues = report(runs)
        assert {i["location"] for i in issues} == {"/about", "/contact"}
        assert any(lost in i["message"] for i in issues)
        assert any(i["details"].get("sectionId") == "undrawable-part" for i in issues)
        assert all(i["details"].get("sectionPosition") for i in issues)
        signatures.append([(i["location"], i["message"]) for i in issues])
        output = capsys.readouterr()
        assert "--apply would be refused" in output.out and "Add --apply" not in output.out
        assert all(i["message"] in output.err for i in issues)
        assert exact_state(db, site) == before
    assert len(calls) == 4 and all(s == signatures[0] for s in signatures)


@pytest.mark.parametrize("fault", ["paragraph", "image", "picture-title", "paragraph-substring", "picture-title-substring"])
def test_missing_content_in_real_drawn_html_is_refused(db, tmp_path, monkeypatch, fault):
    site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, "live")
    before = exact_state(db, site)
    actual = checker.subprocess.run

    def child(argv, **kwargs):
        # Fault injection removes content AFTER real drawing; it never mocks a
        # successful checker. The gate must compare actual returned route HTML.
        result = actual(argv, **kwargs)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        directory = Path(argv[-2])
        media = json.loads((directory / "media.json").read_text())["items"]
        picture = next(m for m in media if m["category"] == "landscapes-series")
        if fault.startswith("paragraph"):
            route, value = "/about", "First paragraph in order."
        elif fault == "image":
            route, value = "/about", next(m["file_path"] for m in media if m["title"] == "First portrait")
        else:
            route = f'/{picture["collection"]}/{picture["category"]}/{picture["slug"]}'
            value = picture["title"]
        assert value in data["routes"][route]
        replacement = f"prefix{value}suffix" if fault.endswith("-substring") else "REMOVED"
        data["routes"][route] = data["routes"][route].replace(value, replacement)
        return subprocess.CompletedProcess(argv, 0, json.dumps(data), result.stderr)

    monkeypatch.setattr(checker.subprocess, "run", child)
    assert cli.main(args + ["--apply", "--fresh"]) == 1
    assert any(("Missing picture" if fault == "image" else "Missing text") in i["message"] for i in report(runs))
    assert exact_state(db, site) == before


@pytest.mark.parametrize("fault", ["json", "envelope", "issues", "html", "missing-route", "exit", "timeout", "spawn"])
def test_checker_protocol_and_process_failures_refuse_without_writes(db, tmp_path, monkeypatch, fault):
    site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, "saved")
    before = exact_state(db, site)

    def child(argv, **kwargs):
        assert kwargs["timeout"] == 30
        if fault == "timeout":
            raise subprocess.TimeoutExpired(argv, 30)
        if fault == "spawn":
            raise OSError("could not spawn checker")
        output = {"json": "not json", "envelope": '{}', "issues": '{"issues":[{}],"routes":{}}',
                  "html": '{"issues":[],"routes":{"/about":42}}',
                  "missing-route": '{"issues":[],"routes":{}}'}.get(fault, '{"issues":[],"routes":{}}')
        return subprocess.CompletedProcess(argv, 1 if fault == "exit" else 0, output, "checker error")

    monkeypatch.setattr(checker.subprocess, "run", child)
    assert cli.main(args + ["--apply", "--replace"]) == 1
    assert report(runs)
    assert exact_state(db, site) == before


def test_slug_reservations_honor_existing_and_replacement_identities(db, tmp_path, monkeypatch):
    _site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, "live")
    assert cli.main(args + ["--apply"]) == 0
    first = json.loads((runs[-1] / "picture-first-snapshot/media.json").read_text())["items"]
    slugs = [(m["title"], m["slug"]) for m in first]
    assert cli.main(args + ["--apply", "--replace"]) == 0
    second = json.loads((runs[-1] / "picture-first-snapshot/media.json").read_text())["items"]
    assert [(m["title"], m["slug"]) for m in second] == slugs
    assert {m["file_path"] for m in first}.isdisjoint({m["file_path"] for m in second})
    assert cli.main(args + ["--apply", "--fresh"]) == 0
    assert report(runs) == []


def test_fresh_snapshot_keeps_the_sites_logo_and_clean_preview_is_read_only(db, tmp_path, monkeypatch, capsys):
    site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, "live")
    with use_site(site.id):
        logo = process_upload_db(db, request=MediaUploadFields(media_role="site_logo", status="published", title="Studio mark"),
                                 raw=png_bytes(), content_type="image/png")
        cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
        assert cfg is not None
        cfg.identity_json = {**cfg.identity_json, "logo_media_key": logo["file_key"], "logo_alt_text": "Studio mark"}
        db.commit()
    before = exact_state(db, site)
    assert cli.main(args) == 0
    assert report(runs) == [] and exact_state(db, site) == before
    assert "applying is allowed" in capsys.readouterr().out
    assert cli.main(args + ["--apply", "--fresh"]) == 0
    snap = runs[-1] / "picture-first-snapshot"
    media = json.loads((snap / "media.json").read_text())["items"]
    identity = json.loads((snap / "site.json").read_text())["site_config"]["identity"]
    assert any(m["file_path"] == logo["file_path"] for m in media)
    assert identity["logo_path"] == logo["file_path"]
    db.expire_all()
    assert db.get(Media, logo["id"]).is_deleted is False
