"""Real live/saved preview, draw gate and apply of synthetic saved-copy findings."""
import json

import pytest
from sqlalchemy import select

from app.core import config
from app.models import CmsPage, Media
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE
from tests.support.helpers.site_import_fidelity import (
    CAPTION,
    EXTERNAL,
    PARAGRAPHS,
    SINGLE,
    fidelity_source,
)
from tests.support.helpers.site_import_picture_first import (
    PictureFirstFetcher,
    dictionaries,
    page_values,
    save_picture_first_source,
    words,
)
from tests.support.helpers.site_import_saved import deny_network, snapshot


@pytest.mark.parametrize("source", ["live", "saved"])
def test_whole_fidelity_preview_and_apply(db, tmp_path, monkeypatch, capsys, source):
    deny_network(monkeypatch)
    bodies, assets = fidelity_source()
    site = create_site(db, name="Effective Studio")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first", "site_name": "Effective Studio"}
        db.commit()
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **kw: PictureFirstFetcher(overrides=bodies))
    runs = []

    def workspace(*args):
        path = tmp_path / f"run-{len(runs)}"
        path.mkdir()
        runs.append(path)
        return path

    monkeypatch.setattr(cli, "import_workspace", workspace)
    args = ["--site", site.slug, "--contact-email", "owner@studio.example"]
    saved = tmp_path / "source"
    if source == "saved":
        save_picture_first_source(saved, bodies, assets)
        before = snapshot(saved)
        args += ["--saved", str(saved)]
    else:
        args += ["--from", BASE]
    assert cli.main(args) == 0
    output = capsys.readouterr()
    assert "check passed" in output.out, output.out + output.err
    assert not list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id)))
    assert not list(db.scalars(select(Media).where(Media.site_id == site.id)))
    records = json.loads((runs[-1] / "not-moved.json").read_text())
    assert [r for r in records if r["reason"].startswith("not moved:")] == [
        {"page": "/contact", "part": "real-form", "reason": "not moved: form"}]
    descriptions = [r for r in records if r["reason"] == "description written, please check"]
    expected = [("/", f"Home, picture {i} — Effective Studio") for i in range(1, 9)] + [
        ("/about", "Ada Painter"), ("/about", "Rowan Potter"), ("/about", "Own title"), ("/contact", "Visit the studio")]
    for page, description in expected:
        matches = [r for r in descriptions if r["page"] == page and r["text"] == description]
        assert len(matches) == 1 and matches[0]["part"]
        assert description in output.out
    assert not any(r["text"] == "Original description" for r in descriptions)
    assert cli.main([*args, "--apply"]) == 0
    output = capsys.readouterr()
    assert "check passed" in output.out, output.out + output.err
    assert json.loads((runs[-1] / "not-moved.json").read_text()) == records
    assert json.loads((runs[-1] / "picture-first-check.json").read_text())["issues"] == []
    db.expire_all()
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    photos = page_values(pages["/"])[0]["photos"]
    assert [p["photo"]["alt"] for p in photos] == [text for path, text in expected if path == "/"]
    assert all(not p.get("title") for p in photos)
    alts = [d["alt"] for d in dictionaries(page_values(pages["/about"])) if d.get("source") == "path"]
    assert alts == ["Ada Painter", "Rowan Potter", "Original description", "Own title"]
    for path, heading, text in [("/page-3", "Long studio story", " ".join(PARAGRAPHS)),
                                ("/many-pictures", "Single paragraph story", SINGLE)]:
        values = page_values(pages[path])
        assert len(values) > 1 and all(len(v.get("body", "")) <= 5000 for v in values)
        assert words(pages[path]).split() == (heading + " " + text).split()
    for paragraph in PARAGRAPHS:
        assert sum(paragraph in v.get("body", "") for v in page_values(pages["/page-3"])) == 1
    header = pages["/portfolios"].content_json["page_header"]
    assert header["intro"] == CAPTION
    links = {link["label"]: link["href"] for link in header["links"]}
    assert links["Outside collection"] == EXTERNAL
    assert (config.MEDIA_DIR / links["Studio article"].removeprefix("/media/")).read_bytes().startswith(b"%PDF")
    assert len(links) == 2
    if source == "saved":
        assert snapshot(saved) == before
