from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.starters import STARTERS
from app.models import CmsPage
from app.services.site_config.style_guide import get_style_guide, set_style_guide
from app.services.site_starters.apply import apply_starter_db, plan_starter_db
from tests.support.payloads.cms_pages import seed_page_row
from tests.support.payloads.section_builder import seed_piece

MAKER = STARTERS["maker_studio"]


def _pages(db: Session) -> dict[str, CmsPage]:
    return {page.path: page for page in db.execute(select(CmsPage)).scalars()}


def test_planning_changes_nothing(db: Session) -> None:
    before = set(_pages(db))
    plan_starter_db(db, MAKER)
    assert set(_pages(db)) == before


def test_apply_creates_the_missing_pages_unpublished_with_their_sections(db: Session) -> None:
    seed_piece(db)
    report = apply_starter_db(db, MAKER)
    about = _pages(db)["/about"]
    assert "/about" in report.created and about.published is False
    assert about.content_json is not None
    assert about.content_json['sections']
    assert all(s['layout'] == 'slot_section.text' and s['content']['values']['body'] for s in about.content_json['sections'])


def test_a_page_already_there_is_kept(db: Session) -> None:
    seed_page_row(db, "/about", content_json={"schema": "page.sections.v1", "sections": []})
    report = apply_starter_db(db, MAKER)
    assert "/about" in report.kept and _pages(db)["/about"].content_json == {"schema": "page.sections.v1", "sections": []}


def test_replace_swaps_the_sections_of_a_page_already_there(db: Session) -> None:
    seed_page_row(db, "/about", content_json={"schema": "page.sections.v1", "sections": []})
    report = apply_starter_db(db, MAKER, replace=True)
    about = _pages(db)["/about"]
    assert "/about" in report.replaced and about.content_json is not None and about.content_json["sections"]


def test_the_style_guide_is_set_only_when_the_site_has_none(db: Session) -> None:
    set_style_guide(db, "Quiet and plain.")
    apply_starter_db(db, MAKER)
    assert get_style_guide(db).style_guide == "Quiet and plain."


def test_applying_twice_adds_nothing(db: Session) -> None:
    apply_starter_db(db, MAKER)
    second = apply_starter_db(db, MAKER)
    assert second.created == [] and set(second.kept) == {page.path for page in MAKER.pages}


def test_gallery_starter_home_has_a_picture_and_a_link(db: Session) -> None:
    seed_piece(db)
    apply_starter_db(db, STARTERS["gallery_flow"])
    home = _pages(db)["/"].content_json
    assert home is not None
    photos, link = home['sections']
    assert photos['content']['values']['photos'][0]['photo']['alt']
    assert link['content']['values']['action']['href'] == '/work'
