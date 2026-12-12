"""IMP-SAV-1: saved CLI import and the gate before destructive services."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from sqlalchemy import select

from app.core import config
from app.db.base import Base
from app.models import CmsPage, Media, SiteConfig, SiteRedirect
from app.services.site_import import saved
from app.services.site_import.apply.sources import source_catalog
from app.services.site_import.fetch import ImportFetchError
from app.services.sites.commands import create_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE, FixtureFetcher
from tests.support.helpers.site_import_saved import (
    FLAGS,
    deny_network,
    raw_path,
    saved_run,
    snapshot,
)
from tests.support.payloads.site_outline import outline_section


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def database_snapshot(db):
    db.expire_all()
    result = {table.name: sorted(repr(tuple(row)) for row in db.execute(select(table)))
              for table in Base.metadata.sorted_tables}
    db.commit()
    return result


def site_content(db, site):
    """Compare live/saved results without generated row IDs or media file names."""
    db.expire_all()
    images = list(db.scalars(select(Media).where(Media.site_id == site.id).order_by(Media.id)))
    paths = {}
    media = []
    for image in images:
        identity = (image.title, image.media_role, image.collection, image.category, image.sort_order)
        for field in ("file_path", "thumb_path"):
            path = getattr(image, field)
            if path:
                paths[path] = repr(identity) + field
        body = (config.MEDIA_DIR / image.file_path.removeprefix("/media/")).read_bytes()
        # Untitled images use their random file key as their public slug in the
        # existing uploader. Normalize that identity, not titled-image addresses.
        slug = image.slug
        if not image.title:
            assert slug == image.file_key
            slug = image.file_key.rsplit("-", 1)[0] + "-UUID"
        media.append((identity, image.description, image.alt_text, image.price, image.status, slug, body))

    def clean(value):
        if isinstance(value, dict):
            return {key: clean(item) for key, item in value.items()}
        if isinstance(value, list):
            return [clean(item) for item in value]
        if isinstance(value, str):
            return paths.get(value, value.replace(site.public_id, "SITE"))
        return value

    pages = list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id).order_by(CmsPage.path)))
    parents = {p.id: p.path for p in pages}
    page_data = [(p.path, p.title, p.template, p.published, p.show_in_nav, p.nav_label, p.nav_order,
                  parents.get(p.nav_parent_id), clean(p.content_json)) for p in pages]
    redirects = sorted((r.from_path, r.to_path) for r in db.scalars(select(SiteRedirect).where(SiteRedirect.site_id == site.id)))
    documents = config.MEDIA_DIR / "sites" / site.public_id / "files"
    docs = sorted((p.name, p.read_bytes()) for p in documents.glob("*") if p.is_file())
    return page_data, sorted(media, key=repr), redirects, docs


@pytest.mark.parametrize("sources", [[], ["--saved", "/run", "--from", BASE],
                                     ["--saved", "/run", "--folder", "/files"], ["--from", BASE, "--folder", "/files"]])
def test_source_options_require_exactly_one_and_name_all_three(sources, capsys):
    with pytest.raises(SystemExit) as exc:
        cli.parse_args(["--site", "test", *sources])
    assert exc.value.code == 2
    error = capsys.readouterr().err
    assert all(flag in error for flag in ("--from", "--folder", "--saved"))


@pytest.mark.parametrize("source", ["plan", "sitemap"])
def test_preview_rereads_raw_and_reports_separate_workspace(db, tmp_path, capsys, source):
    folder = tmp_path / "old-run"
    expected, _, _ = saved_run(folder)
    if source == "sitemap":
        (folder / "plan.json").unlink()
    else:
        # The plan is deliberately stale: only its source_url may be trusted.
        (folder / "plan.json").write_text(json.dumps({"source_url": BASE, "pages": []}))
    site = create_site(db, name="Studio")
    before, state = snapshot(folder), database_snapshot(db)
    assert cli.main(["--site", site.slug, "--saved", str(folder), *FLAGS]) == 0
    output = capsys.readouterr().out
    plan = Path(next(line.removeprefix("Plan saved to ") for line in output.splitlines() if line.startswith("Plan saved to ")))
    assert str(folder) in output and folder not in plan.parents
    assert json.loads(plan.read_text()) == expected.model_dump(mode="json")
    assert "Old site colors:" in output and "#1f4e5f" in output
    assert snapshot(folder) == before and database_snapshot(db) == state


def test_no_source_fails_clearly(db, tmp_path, capsys):
    site = create_site(db, name="Studio")
    assert cli.main(["--site", site.slug, "--saved", str(tmp_path)]) == 1
    assert "No usable source" in capsys.readouterr().err


def test_successful_saved_apply_equals_live_including_documents_and_redirects(db, tmp_path, monkeypatch, capsys):
    folder = tmp_path / "old-run"
    _, _, overrides = saved_run(folder)
    live = create_site(db, name="Studio", slug="live")
    target = create_site(db, name="Studio", slug="saved")
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: FixtureFetcher(overrides=overrides))
    assert cli.main(["--site", live.slug, "--from", BASE, "--apply", *FLAGS]) == 0
    capsys.readouterr()
    before = snapshot(folder)
    # Delete assets at the writer boundary: only the preflight's cached bytes remain.
    writer = cli.apply_spec

    def apply_after_removing_sources(db, spec, fetcher, **kwargs):
        for directory, pattern in (("pictures", "*.png"), ("documents", "*.pdf")):
            for path in (folder / directory).glob(pattern):
                path.unlink()
        return writer(db, spec, fetcher, **kwargs)

    monkeypatch.setattr(cli, "apply_spec", apply_after_removing_sources)
    assert cli.main(["--site", target.slug, "--saved", str(folder), "--apply", *FLAGS]) == 0
    output = capsys.readouterr().out
    assert "Image left out" not in output and "Document left on" not in output
    result = site_content(db, target)
    assert result == site_content(db, live)
    assert all(result)
    palette = db.scalars(select(SiteConfig).where(SiteConfig.site_id == target.id)).one().theme_json["colors"]["palette"]
    assert palette["source"] == "old_site" and palette["brand"] == "#1f4e5f"
    # All surviving source files stayed byte-for-byte and timestamp identical.
    assert all(before[key] == value for key, value in snapshot(folder).items())


@pytest.mark.parametrize("flag", ["--fresh", "--replace", None])
def test_preflight_reports_every_failure_and_preserves_populated_site(db, tmp_path, monkeypatch, capsys, flag):
    folder = tmp_path / "old-run"
    _, spec, overrides = saved_run(folder)
    site = create_site(db, name="Studio")
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: FixtureFetcher(overrides=overrides))
    assert cli.main(["--site", site.slug, "--from", BASE, "--apply", *FLAGS]) == 0
    capsys.readouterr()
    # One indexed image is missing; one unlisted image's HTTP fallback fails;
    # the indexed document is missing. No replacement may be tried for indexed files.
    manifest = folder / "pictures/manifest.json"
    entries = json.loads(manifest.read_text())["downloaded"]
    (folder / "pictures" / entries[0]["file"]).unlink()
    unlisted = entries.pop(1)["source"]
    manifest.write_text(json.dumps({"downloaded": entries}))
    (folder / "documents/file-0.pdf").unlink()
    attempts = []

    class Unavailable:
        def __init__(self, *args, **kwargs):
            pass

        def get_file(self, url, **kwargs):
            attempts.append(url)
            raise ImportFetchError("Unavailable " + url)

    monkeypatch.setattr(saved, "HttpFetcher", Unavailable)
    before, disk, state = snapshot(folder), snapshot(config.MEDIA_DIR), database_snapshot(db)
    args = ["--site", site.slug, "--saved", str(folder), "--apply", *FLAGS]
    assert cli.main(args + ([flag] if flag else [])) == 1
    report = capsys.readouterr().err
    assert entries[0]["source"] in report and unlisted in report and spec.documents[0].url in report
    assert attempts and all(url.split("?")[0] == unlisted for url in attempts)
    assert database_snapshot(db) == state
    assert snapshot(config.MEDIA_DIR) == disk and snapshot(folder) == before


@pytest.mark.parametrize("flag", ["--family-colors", "--keep-design"])
def test_saved_design_flags_do_not_read_colors(db, tmp_path, monkeypatch, capsys, flag):
    saved_run(tmp_path)
    site = create_site(db, name="Studio")

    def no_colors(*args, **kwargs):
        raise AssertionError("Color reads must be disabled")

    monkeypatch.setattr(cli, "read_old_site_colors", no_colors)
    assert cli.main(["--site", site.slug, "--saved", str(tmp_path), "--apply", flag, *FLAGS]) == 0
    output = capsys.readouterr().out
    assert "Old site colors:" not in output
    if flag == "--keep-design":
        assert "Design:" not in output


def test_missing_saved_stylesheet_never_uses_http(db, tmp_path, capsys):
    saved_run(tmp_path)
    raw_path(tmp_path, BASE + "/site.css").unlink()
    site = create_site(db, name="Studio")
    assert cli.main(["--site", site.slug, "--saved", str(tmp_path), *FLAGS]) == 0
    assert "saved copy" in capsys.readouterr().out


@pytest.mark.parametrize("missing", [False, True])
def test_saved_outline_rereads_raw_and_uses_the_same_asset_gate(db, tmp_path, capsys, missing):
    folder = tmp_path / "old-run"
    plan, _, _ = saved_run(folder)
    catalog = source_catalog(plan)
    outline = {
        "pages": [
            {"path": "/", "title": "Home", "from_pages": ["/"], "sections": [
                outline_section("hero", "beside", {"title": "Studio"}),
            ]},
            {"path": "/about", "title": "Press", "from_pages": [p.path for p in catalog.pages if p.path != "/"],
             "sections": [outline_section("link_list", "stacked", {"title": "Press", "links": [
                 {"link": {"label": "Article", "document": key}} for key in catalog.documents
             ]})]},
        ],
        "menu": ["/about"], "dropped": [],
    }
    (folder / "outline.json").write_text(json.dumps(outline))
    # An outline is reused, but its old plan must not substitute for raw pages.
    (folder / "plan.json").write_text(json.dumps({"source_url": BASE}))
    if missing:
        (folder / "documents/file-0.pdf").unlink()
    site = create_site(db, name="Studio")
    before, state = snapshot(folder), database_snapshot(db)
    result = cli.main(["--site", site.slug, "--saved", str(folder), "--outline", str(folder),
                       "--apply", "--fresh", *FLAGS])
    assert result == (1 if missing else 0)
    output = capsys.readouterr()
    if missing:
        assert "Document unavailable" in output.err
        assert database_snapshot(db) == state
    else:
        assert "Stored 1 of 1 documents" in output.out
        db.expire_all()
        assert db.scalars(select(CmsPage).where(CmsPage.path == "/about")).one().title == "Press"
    assert snapshot(folder) == before


def test_live_missing_image_and_document_remain_best_effort(db, tmp_path, monkeypatch, capsys):
    _, spec, overrides = saved_run(tmp_path)
    site = create_site(db, name="Studio")
    missing = {spec.media[0].image_url, spec.documents[0].url}
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: FixtureFetcher(overrides=overrides, missing_images=missing))
    assert cli.main(["--site", site.slug, "--from", BASE, "--apply", *FLAGS]) == 0
    output = capsys.readouterr().out
    assert "Image left out:" in output and "Document left on the old site:" in output
    db.expire_all()
    assert any(spec.documents[0].url in json.dumps(p.content_json) for p in db.scalars(select(CmsPage)))
