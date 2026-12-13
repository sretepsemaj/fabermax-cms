"""SEO is prepared before real drawing, never written by preview or a failed gate."""
from __future__ import annotations

import json

import pytest
from sqlalchemy import select

from app.models import CmsPage, SiteConfig
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages.commands import create_admin_page_db
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from app.services.sites.queries import get_default_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers import site_import_gate as helper
from tests.support.helpers.site_import import BASE, FixtureFetcher
from tests.support.helpers.site_import_picture_first import picture_first_source
from tests.support.helpers.site_import_saved import deny_network


@pytest.mark.parametrize("source", ["live", "saved"])
def test_seo_is_checked_saved_and_not_written_on_dry_run_or_gate_failure(db, tmp_path, monkeypatch, capsys, source):
    deny_network(monkeypatch)
    bodies, assets, definitions = picture_first_source()
    for key, value in list(bodies.items()):
        if key.endswith("?format=json"):
            data = json.loads(value)
            data["website"].update(siteTitle="Old Studio", siteDescription="Old pictures and stories.")
            data["collection"].update(seoTitle="Shared old title", seoDescription="Old description words.")
            if key == "/contact?format=json":
                data["collection"].update(seoTitle="/contact", seoDescription="press release.pdf")
            bodies[key] = json.dumps(data)
    monkeypatch.setattr(helper, "picture_first_source", lambda: (bodies, assets, definitions))
    site, args, runs, _ = helper.gate_setup(db, tmp_path, monkeypatch, source)
    with use_site(site.id):
        create_admin_page_db(db, CmsPageCreate(title="Sentinel", path="/sentinel", template="content", nav_label=None, seo_title="Shared old title", seo_description="Owner description words."))
    before = helper.exact_state(db, site)
    assert cli.main(args) == 0
    assert helper.exact_state(db, site) == before
    assert "SEO:" in capsys.readouterr().out
    assert cli.main(args + ["--apply"]) == 0
    assert "retained" in capsys.readouterr().out
    checked = json.loads((runs[-1] / "picture-first-snapshot/pages.json").read_text())["items"]
    defaults = json.loads((runs[-1] / "picture-first-snapshot/site.json").read_text())["site_config"]["seo_defaults"]
    assert defaults == {"title": "Old Studio", "description": "Old pictures and stories."}
    assert "seo_unchecked" not in json.dumps(checked)
    db.expire_all()
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
    assert {p["path"]: (p["seo_title"], p["seo_description"]) for p in checked} == {p.path: (p.seo_title, p.seo_description) for p in pages.values()}
    assert db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id)).seo_defaults_json == defaults
    assert len({p.seo_title for p in pages.values()}) == len(pages)
    assert all(p.seo_unchecked == (p.path != "/sentinel") for p in pages.values())
    assert pages["/contact"].seo_title.startswith("Contact | ")
    assert pages["/contact"].seo_description.startswith("Visit the studio")
    before = helper.exact_state(db, site)
    build = cli.build_picture_first_spec

    def broken(*args, **kwargs):
        spec = build(*args, **kwargs)
        spec.pages[0].content["sections"].append({"id": "bad", "type": "slot_section", "layout": "slot_section.hero", "content": {"values": {"title": "Unsupported"}}})
        return spec

    monkeypatch.setattr(cli, "build_picture_first_spec", broken)
    for flags in (["--apply"], ["--apply", "--fresh"], ["--apply", "--replace"], []):
        assert cli.main(args + flags) == (1 if flags else 0)
        assert helper.exact_state(db, site) == before


def test_classic_does_not_generate_seo_or_review_state(db, tmp_path, monkeypatch):
    deny_network(monkeypatch)
    site = get_default_site(db)
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "classic"}
        cfg.seo_defaults_json = {"title": "Owner title", "description": "Owner description"}
        db.commit()
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **kw: FixtureFetcher())
    monkeypatch.setattr(cli, "import_workspace", lambda *a: tmp_path)
    assert cli.main(["--site", site.slug, "--from", BASE, "--apply"]) == 0
    db.expire_all()
    pages = list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id)))
    assert pages and all(not p.seo_title and not p.seo_description and not p.seo_unchecked for p in pages)
    assert cfg.seo_defaults_json == {"title": "Owner title", "description": "Owner description"}
