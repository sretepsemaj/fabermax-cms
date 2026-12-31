from __future__ import annotations

import json
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.footer.queries import get_footer
from app.services.header_nav.queries import get_header_nav
from app.services.site_config.queries import get_site_config
from app.services.site_config.style_guide import get_style_guide
from app.services.sites.context import use_site
from app.utils.scripts.apply_site_content import CONTENT_DIR, main
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import page_payload

CONTENT = {
    "site_slug": "fabermax",
    "invite_href": "mailto:hello@example.com",
    "settings": {"identity": {"site_name": "FaberMax"}, "theme": {"colors": {"button": {"bg": "#0f766e"}}}},
    "pages": [
        {"title": "Home", "path": "/", "template": "home", "nav_label": "Home", "nav_order": 1, "sections": [
            {"type": "slot_section", "layout": "slot_section.call_to_action", "content": {
                "values": {"action": {"label": "Pricing", "target_type": "external_url", "href": "/pricing"}}}}]},
        {"title": "Pricing", "path": "/pricing", "template": "content", "nav_label": "Pricing", "nav_order": 2, "sections": [
            {"type": "slot_section", "layout": "slot_section.call_to_action", "content": {"values": {
                "title": "Price", "text": "One price.",
                "action": {"label": "Request an invite", "href": "$invite"}}}}]},
    ],
}


def _write(tmp_path: Path, content: dict) -> Path:
    path = tmp_path / "site.json"
    path.write_text(json.dumps(content))
    return path


def _paths(db: Session, site_id: int) -> set[str]:
    db.expire_all()
    return set(db.execute(select(CmsPage.path).where(CmsPage.site_id == site_id)).scalars())


def test_apply_sets_pages_and_settings_and_removes_other_pages(sites: TwoSiteOwners, db: Session, tmp_path: Path) -> None:
    sites.landing.client.post("/api/admin/v1/pages", json=page_payload("/old-test-page"))
    site = sites.landing.site

    assert main([site.slug, "--file", str(_write(tmp_path, CONTENT))]) == 0

    assert _paths(db, site.id) == {"/", "/pricing"}
    with use_site(site.id):
        config = get_site_config(db)
    assert config.identity.site_name == "FaberMax"
    pricing = db.execute(select(CmsPage).where(CmsPage.site_id == site.id, CmsPage.path == "/pricing")).scalar_one()
    assert pricing.content_json is not None
    action = pricing.content_json["sections"][0]["content"]["values"]["action"]
    assert action["href"] == "mailto:hello@example.com"


def test_apply_leaves_other_sites_alone(sites: TwoSiteOwners, db: Session, tmp_path: Path) -> None:
    sites.customer.client.post("/api/admin/v1/pages", json=page_payload("/gallery"))

    assert main([sites.landing.site.slug, "--file", str(_write(tmp_path, CONTENT))]) == 0

    assert "/gallery" in _paths(db, sites.customer.site.id)


def test_dry_run_shows_the_changes_and_makes_none(
    sites: TwoSiteOwners, db: Session, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    site = sites.landing.site
    before = _paths(db, site.id)

    assert main([site.slug, "--file", str(_write(tmp_path, CONTENT)), "--dry-run"]) == 0

    assert _paths(db, site.id) == before
    out = capsys.readouterr().out
    assert "would create /pricing" in out
    assert "would set theme and settings" in out


def test_invalid_content_is_refused_before_anything_changes(
    sites: TwoSiteOwners, db: Session, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    site = sites.landing.site
    before = _paths(db, site.id)
    broken = {**CONTENT, "pages": [{**CONTENT["pages"][1], "template": "no-such-template"}]}

    assert main([site.slug, "--file", str(_write(tmp_path, broken))]) == 1

    assert _paths(db, site.id) == before
    assert "is not valid" in capsys.readouterr().err


def test_unknown_site_is_refused(db: Session, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["no-such-site", "--file", str(_write(tmp_path, CONTENT))]) == 1

    assert "No site with slug" in capsys.readouterr().err


def test_the_fabermax_content_file_is_valid(sites: TwoSiteOwners, tmp_path: Path) -> None:
    # The file that goes live: it must pass the same checks as an admin edit.
    assert main([sites.landing.site.slug, "--file", str(CONTENT_DIR / "fabermax.json"), "--dry-run"]) == 0


def test_the_fabermax_content_file_applies_as_a_words_only_site(sites: TwoSiteOwners, db: Session) -> None:
    # DES-HOM-4: the live file really saves, not only validates, with no pictures.
    assert main([sites.landing.site.slug, "--file", str(CONTENT_DIR / "fabermax.json")]) == 0

    file = json.loads((CONTENT_DIR / "fabermax.json").read_text())
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == sites.landing.site.id))}
    assert set(pages) == {page["path"] for page in file["pages"]}
    contents = {path: page.content_json or {} for path, page in pages.items()}
    assert pages["/"].template == "home" and contents["/"]["show_page_header"] is False
    sections = [s for content in contents.values() for s in content["sections"]]
    assert {s["layout"] for s in sections} == {"slot_section.text", "slot_section.call_to_action"}
    actions = [s["content"]["values"]["action"]["href"] for s in sections if s["layout"] == "slot_section.call_to_action"]
    assert file["invite_href"] in actions and "$invite" not in json.dumps(list(contents.values()))

    # DES-HDR-3: its own look, in the login's colours, with Log in in the header (and so the footer).
    with use_site(sites.landing.site.id):
        config, header, footer = get_site_config(db), get_header_nav(db), get_footer(db)
    assert config.identity.look == "own"
    palette = config.theme.colors.palette if config.theme.colors else None
    assert palette is not None and (palette.background, palette.accent) == ("#fafaf7", "#1e40af")
    assert (header.extra_link_label, header.extra_link_href) == ("Log in", "/login")
    # The footer lists the header's extra link with its pages, so no separate footer link.
    assert not footer.show_custom_links and footer.content.custom_links == []


def test_header_and_footer_choices_go_on_top_of_the_saved_ones(sites: TwoSiteOwners, db: Session, tmp_path: Path) -> None:
    content = {**CONTENT, "header": {"extra_link_label": "Log in", "extra_link_href": "/login"},
               "footer": {"show_custom_links": True}}
    with use_site(sites.landing.site.id):
        before_header, before_footer = get_header_nav(db), get_footer(db)

    assert main([sites.landing.site.slug, "--file", str(_write(tmp_path, content))]) == 0

    with use_site(sites.landing.site.id):
        header, footer = get_header_nav(db), get_footer(db)
    assert header.extra_link_href == "/login" and header.layout_preset == before_header.layout_preset
    assert footer.show_custom_links and footer.content.copyright == before_footer.content.copyright


def test_a_bad_header_choice_is_refused_before_any_change(sites: TwoSiteOwners, db: Session, tmp_path: Path) -> None:
    content = {**CONTENT, "header": {"extra_link_label": "Log in"}}
    before = _paths(db, sites.landing.site.id)
    assert main([sites.landing.site.slug, "--file", str(_write(tmp_path, content))]) == 1
    assert _paths(db, sites.landing.site.id) == before


def test_apply_sets_the_style_guide_when_the_file_has_one(sites: TwoSiteOwners, db: Session, tmp_path: Path) -> None:
    content = {**CONTENT, "style_guide": "Calm and modern."}

    assert main([sites.landing.site.slug, "--file", str(_write(tmp_path, content))]) == 0

    with use_site(sites.landing.site.id):
        assert get_style_guide(db).style_guide == "Calm and modern."
