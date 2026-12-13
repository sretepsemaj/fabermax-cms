"""Review regressions using the actual offline CLI and temporary database."""
from __future__ import annotations

import json

import pytest
from sqlalchemy import select

from app.models import CmsPage, Media, SiteRedirect
from app.services.menu.queries import get_menu_db
from app.services.sites.context import use_site
from tests.support.helpers.site_import_picture_first import (
    GALLERIES,
    page_values,
    picture_first_source,
    run_picture_first_cli,
    unsupported_description,
)
from tests.support.helpers.site_import_saved import deny_network


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


@pytest.mark.parametrize("source", ["live", "saved"])
def test_visible_gallery_reports_menu_limit_without_changing_hub_order(db, tmp_path, monkeypatch, capsys, source):
    bodies, assets, _ = picture_first_source()
    # Landscapes is second in the hub, but first in the flat source menu.
    nav = [("/landscapes-series", "Start with landscapes"), ("/portfolios", "All work"),
           ("/desert-greens", "Then greens")]
    bodies["/"] = '<header><nav id="mainNavigation">' + "".join(
        f'<a href="{path}">{label}</a>' for path, label in nav) + "</nav></header>"
    site, workspace = run_picture_first_cli(db, tmp_path, monkeypatch, bodies, assets, source=source)
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    galleries = [pages["/portfolios" + path] for path in GALLERIES]
    assert all(p.nav_parent_id == pages["/portfolios"].id for p in galleries)
    assert sorted(galleries, key=lambda p: p.nav_order) == galleries
    with use_site(site.id):
        menu = get_menu_db(db)
    assert [(p.path, p.label) for p in menu.items] == [("/portfolios", "All work")]
    assert [(p.path, p.label) for p in menu.items[0].children] == [
        ("/portfolios/desert-greens", "Then greens"), ("/portfolios/landscapes-series", "Start with landscapes")]
    reason = "menu place not moved: this gallery was in the old menu; it is listed under Portfolios"
    records = json.loads((workspace / "not-moved.json").read_text())
    output = capsys.readouterr().out
    for path in ("/landscapes-series", "/desert-greens"):
        found = [r for r in records if r["page"] == path and r["reason"] == reason]
        assert len(found) == 1 and "menu" in found[0]["part"]
        assert f"{path}: {reason}" in output
    assert not any(r["page"] == "/white-sands" and r["reason"] == reason for r in records)


@pytest.mark.parametrize("source", ["live", "saved"])
def test_identical_slideshow_with_video_redirects_and_reports_both_sources(db, tmp_path, monkeypatch, capsys, source):
    bodies, assets, _ = picture_first_source()
    for path in ("/", "/slideshow"):
        data = json.loads(bodies[path + "?format=json"])
        data["mainContent"] = '<video id="home-video"></video>'
        bodies[path + "?format=json"] = json.dumps(data)
    site, workspace = run_picture_first_cli(db, tmp_path, monkeypatch, bodies, assets, source=source)
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    assert not any(p.path.endswith("/slideshow") for p in pages.values())
    assert len(page_values(pages["/"])[0]["photos"]) == 8
    redirects = {r.from_path: r.to_path for r in db.scalars(select(SiteRedirect).where(SiteRedirect.site_id == site.id))}
    assert redirects["/slideshow"] == "/"
    records = json.loads((workspace / "not-moved.json").read_text())
    assert [r for r in records if r["part"] == "home-video"] == [
        {"page": path, "reason": "not moved: video", "part": "home-video"} for path in ("/", "/slideshow")]
    output = capsys.readouterr().out
    assert "/: not moved: video (home-video)" in output
    assert "/slideshow: not moved: video (home-video)" in output


@pytest.mark.parametrize("source", ["live", "saved"])
@pytest.mark.parametrize("apply", [False, True])
def test_gallery_item_omissions_persist_and_end_summary_with_item_identity(db, tmp_path, monkeypatch, capsys, source, apply):
    bodies, assets, _ = picture_first_source()
    data = json.loads(bodies["/landscapes-series?format=json"])
    for item in data["items"]:
        item["body"] = unsupported_description()
    bodies["/landscapes-series?format=json"] = json.dumps(data)
    site, workspace = run_picture_first_cli(db, tmp_path, monkeypatch, bodies, assets, source=source, apply=apply)
    records = json.loads((workspace / "not-moved.json").read_text())
    records = [r for r in records if r["page"] == "/landscapes-series" and r["reason"].startswith("not moved:")]
    assert records == [
        {"page": "/landscapes-series", "item": item["fullUrl"], "reason": f"not moved: {kind}", "part": f"item-{part}"}
        for item in data["items"] for kind, part in [("video", "video"), ("iframe", "frame"), ("form", "form")]]
    output = capsys.readouterr().out
    end = output.rfind("Created " if apply else "Nothing was changed")
    for record in records:
        assert output.find(f"{record['page']}: {record['reason']} ({record['item']}: {record['part']})") > end
    assert (workspace / "plan.json").is_file()
    media = list(db.scalars(select(Media).where(Media.site_id == site.id, Media.category == "landscapes-series")))
    if apply:
        assert len(media) == 2
        assert all(m.description == (
            "Before the video.\n\nVideo caption.\n\nBetween video and frame.\n\nBefore the form.\n\nAfter the form.")
            for m in media)
    else:
        assert media == []
