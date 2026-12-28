from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.picture_first_draws import DRAWS
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.models import CmsPage
from app.services.cms_pages.template_gallery import (
    gallery_sections_db,
    write_template_gallery_db,
)
from tests.support.payloads.section_builder import PIECE_PATH, seed_piece


def test_the_gallery_has_every_template_in_every_look(db: Session) -> None:
    sections = gallery_sections_db(db)
    assert all(s["layout"] != "slot_section.doorways" for s in sections)
    assert len(sections) == sum(len(layout.variants) for key, layout in BUILTIN_LAYOUTS.items() if key != "slot_section.doorways")


def test_first_looks_gives_each_template_once_in_its_first_look(db: Session) -> None:
    sections = gallery_sections_db(db, first_looks=True)

    assert [section["settings"]["variant"] for section in sections] == [layout.variants[0].key for key, layout in BUILTIN_LAYOUTS.items() if key != "slot_section.doorways"]


def test_the_gallery_uses_the_sites_own_photos_and_collection(db: Session) -> None:
    seed_piece(db)
    hero = next(s for s in gallery_sections_db(db) if s["layout"] == "slot_section.hero")
    showcase = next(s for s in gallery_sections_db(db) if s["layout"] == "slot_section.collection_showcase")
    assert hero["content"]["values"]["photo"]["path"] == PIECE_PATH
    assert showcase["content"]["values"]["pieces"]["collection"] == "necklaces"


def test_the_gallery_page_saves_through_the_page_checks_and_stays_out_of_the_menu(db: Session) -> None:
    seed_piece(db)
    write_template_gallery_db(db)
    write_template_gallery_db(db)
    pages = db.execute(select(CmsPage).where(CmsPage.path == "/templates")).scalars().all()
    assert len(pages) == 1 and pages[0].show_in_nav is False
    assert pages[0].content_json is not None
    layouts = [s['layout'] for s in pages[0].content_json['sections']]
    assert set(layouts) == {key for key in BUILTIN_LAYOUTS if key in DRAWS['write']['story']}
    assert len(layouts) == len(set(layouts))
