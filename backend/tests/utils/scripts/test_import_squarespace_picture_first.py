"""Actual CLI/writer persistence, offline, against each test's temporary database."""
from __future__ import annotations

import json
import re

import pytest
from sqlalchemy import select

from app.core import config
from app.models import CmsPage, Media, SiteRedirect
from app.services.menu.queries import get_menu_db
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE, PDF_BYTES
from tests.support.helpers.site_import_picture_first import (
    GALLERIES,
    NAV,
    PictureFirstFetcher,
    assert_drawable,
    assert_ordered_words,
    dictionaries,
    page_values,
    picture_first_source,
    save_picture_first_source,
)
from tests.support.helpers.site_import_saved import deny_network, snapshot


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


@pytest.mark.parametrize("source,starter,found_email", [("live", False, False), ("saved", False, False),
                                                       ("live", True, False), ("saved", True, True)])
def test_cli_preserves_source_pages_and_actual_stored_addresses(db, tmp_path, monkeypatch, capsys, source, starter, found_email):
    bodies, assets, definitions = picture_first_source(found_email=found_email)
    fetcher = PictureFirstFetcher(overrides=bodies)
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: fetcher)
    workspace = tmp_path / "new-run"
    workspace.mkdir()
    monkeypatch.setattr(cli, "import_workspace", lambda *a: workspace)
    site = create_site(db, name="Synthetic Studio")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first"}
        db.commit()
    args = ["--site", site.slug, "--apply"]
    if not found_email:
        args += ["--contact-email", "owner@studio.example"]
    if starter:
        # Without --keep-design too: source pages and identity must still win.
        args += ["--starter", "maker_studio", "--collection", "ignored", "--outline", "does-not-exist"]
    folder = tmp_path / "source"
    if source == "saved":
        save_picture_first_source(folder, bodies, assets)
        before = snapshot(folder)
        args += ["--saved", str(folder)]
    else:
        args += ["--from", BASE]
        before = None
    assert cli.main(args) == 0
    output = capsys.readouterr().out
    if before is not None:
        assert snapshot(folder) == before
    db.expire_all()
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    assert {path: p.title for path, p in pages.items()} == {
        ("/portfolios" + path if path in GALLERIES else path): data["title"]
        for path, data in definitions.items() if path != "/slideshow"}
    assert all(p.published for p in pages.values())
    assert {p.path for p in pages.values() if p.show_in_nav} == {path for path, _ in NAV}
    with use_site(site.id):
        menu = get_menu_db(db)
    assert [(p.path, p.label) for p in menu.items] == NAV
    assert all(not p.children for p in menu.items)
    hub = pages["/portfolios"]
    galleries = [pages["/portfolios" + path] for path in GALLERIES]
    assert hub.template == "media"
    assert all(p.template == "media" and p.nav_parent_id == hub.id for p in galleries)
    assert sorted(galleries, key=lambda p: p.nav_order) == galleries
    assert pages["/empty"].template == "content" and page_values(pages["/empty"]) == []
    assert_ordered_words(pages["/page-3"], ["Continued story", "This old address stays."])
    media = list(db.scalars(select(Media).where(Media.site_id == site.id, Media.is_deleted.is_(False))))
    by_path = {m.file_path: m for m in media}
    works = [m for m in media if m.collection == "portfolios"]
    assert {m.title for m in works} == {"Blue Mesa", "Quiet Road", "Green Morning"}
    assert {m.category for m in works} == {"landscapes-series", "desert-greens"}
    assert all(m.status == "published" and m.media_role == "media_image" for m in works)
    mesa = next(m for m in works if m.title == "Blue Mesa")
    assert all(word in mesa.description for word in ["Blue mesa description.", "12 x 16", "Pastel on paper", "$250"])
    home = page_values(pages["/"])
    assert [s["layout"] for s in pages["/"].content_json["sections"]] == ["slot_section.gallery_strip", "slot_section.call_to_action"]
    assert [p["title"] for p in home[0]["photos"]] == [f"Home view {i}" for i in range(1, 9)]
    assert [by_path[p["photo"]["path"]].title for p in home[0]["photos"]] == [f"Home view {i}" for i in range(1, 9)]
    assert home[1]["action"]["href"] == "/portfolios" and home[1]["action"]["label"] == "Portfolios"
    assert_ordered_words(pages["/about"], ["First chapter", "First paragraph in order.", "the outside story",
                                        "Second chapter", "Second paragraph in order.", "the landscapes", "the mesa picture", "the slideshow"])
    about = page_values(pages["/about"])
    assert [d["alt"] for d in dictionaries(about) if d.get("source") == "path" and d.get("path")] == ["First portrait", "Second portrait"]
    links = re.findall(r'href=\\?"([^"\\]+)', json.dumps(about))
    destination = f"/portfolios/landscapes-series/{mesa.slug}"
    assert all(link in links for link in ["https://outside.example/story", "/portfolios/landscapes-series", destination, "/"])
    press = pages["/selected-press"]
    assert_ordered_words(press, ["Read these publications.", "First publication", "Second publication"])
    docs = [item["link"] for v in page_values(press) for item in v.get("links", [])]
    assert len(docs) == 2
    for document in docs:
        assert document["href"].startswith("/media/")
        assert (config.MEDIA_DIR / document["href"].removeprefix("/media/")).read_bytes() == PDF_BYTES
    contact = pages["/contact"]
    assert contact.template == "contact"
    assert_ordered_words(contact, ["Visit the studio", "Before the form.", "After the form."])
    visit = page_values(contact)[-1]
    assert visit["email"]["href"] == "mailto:" + ("found@studio.example" if found_email else "owner@studio.example")
    assert visit["photo"]["alt"] == "The studio door" and visit["photo"]["path"] in by_path
    overflow = pages["/many-pictures"]
    assert_ordered_words(overflow, ["Before the pictures.", *[word for i in range(1, 7) for word in
                         (f"Picture heading {i}", f"Picture words {i}.")], "Before the video.", "After the video."])
    assert [d["alt"] for d in dictionaries(page_values(overflow)) if d.get("source") == "path" and d.get("path")] == [
        f"Extra picture {i}" for i in range(1, 5)]
    for page in pages.values():
        assert_drawable(page)
    redirects = {r.from_path: r.to_path for r in db.scalars(select(SiteRedirect).where(SiteRedirect.site_id == site.id))}
    assert all(redirects[path] == "/portfolios" + path for path in GALLERIES)
    assert redirects["/slideshow"] == "/" and redirects["/landscapes-series/old-mesa"] == destination
    for old, title in [("/landscapes-series/old-road", "Quiet Road"), ("/desert-greens/old-green", "Green Morning")]:
        row = next(m for m in works if m.title == title)
        assert redirects[old] == f"/{row.collection}/{row.category}/{row.slug}"
    records = json.loads((workspace / "not-moved.json").read_text())
    assert any(r["page"] == "/contact" and r["reason"] == "not moved: form" for r in records)
    assert len([r for r in records if r["reason"] == "not moved: more than four pictures on a page"]) == 2
    assert any(r["reason"] == "not moved: video" for r in records)
    assert output.rfind("not moved:") > output.rfind("Created ")
    assert all(f"{r['page']}: {r['reason']}" in output for r in records)
    assert (workspace / "plan.json").is_file()
    if source == "live":
        assert len(fetcher.files) == len(set(fetcher.files)), "preflight bytes must be reused"


@pytest.mark.parametrize("source", ["live", "saved"])
def test_picture_first_preflight_names_all_failures_before_fresh(db, tmp_path, monkeypatch, capsys, source):
    bodies, assets, _ = picture_first_source()
    missing = {"https://images.example/mesa.png", "https://images.example/contact.png", BASE + "/s/first.pdf"}
    fetcher = PictureFirstFetcher(overrides=bodies, missing_images=missing)
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: fetcher)
    workspace = tmp_path / "new-run"
    workspace.mkdir()
    monkeypatch.setattr(cli, "import_workspace", lambda *a: workspace)
    site = create_site(db, name="Preflight")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first"}
        db.commit()
    folder = tmp_path / "source"
    if source == "saved":
        save_picture_first_source(folder, bodies, assets)
        for directory, key in [("pictures", "downloaded"), ("documents", "documents")]:
            for entry in json.loads((folder / directory / "manifest.json").read_text())[key]:
                if entry["source"] in missing:
                    (folder / directory / entry["file"]).unlink()
        before = snapshot(folder)
        args = ["--saved", str(folder)]
    else:
        args = ["--from", BASE]
        before = None
    disk = snapshot(config.MEDIA_DIR)
    # Any attempt to clear or write is a failure, not just an empty final database.
    def forbidden(*args, **kwargs):
        raise AssertionError("mutation before complete acquisition")
    monkeypatch.setattr(cli, "clear_site_content_db", forbidden)
    monkeypatch.setattr(cli, "apply_spec", forbidden)
    assert cli.main(["--site", site.slug, *args, "--apply", "--fresh"]) == 1
    error = capsys.readouterr().err
    assert all(url in error for url in missing)
    assert snapshot(config.MEDIA_DIR) == disk
    if before is not None:
        assert snapshot(folder) == before


def test_preview_saves_and_ends_with_not_moved_report(db, tmp_path, monkeypatch, capsys):
    bodies, _, _ = picture_first_source()
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: PictureFirstFetcher(overrides=bodies))
    monkeypatch.setattr(cli, "import_workspace", lambda *a: tmp_path)
    site = create_site(db, name="Preview")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first"}
        db.commit()
    assert cli.main(["--site", site.slug, "--from", BASE]) == 0
    records = json.loads((tmp_path / "not-moved.json").read_text())
    output = capsys.readouterr().out
    assert output.rfind("not moved:") > output.rfind("Nothing was changed")
    assert all(f"{r['page']}: {r['reason']}" in output for r in records)
    assert not list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id)))
