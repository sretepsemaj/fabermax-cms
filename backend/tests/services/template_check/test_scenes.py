from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session

from app.services.template_check.scenes import FOOTER, PAGE_TOP, Scene, scene_pages_db
from tests.support.payloads.cms_pages import seed_page_row

BANNER = {"id": "s1", "type": "slot_section", "layout": "slot_section.piece_banner", "settings": {"variant": "names_on_hover"}}


def _build(tmp_path: Path, *pages: str) -> Path:
    for path in pages:
        (tmp_path / path.strip("/") / "index.html").parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path.strip("/") / "index.html").write_text("page")
    return tmp_path


def test_each_section_of_the_home_is_a_scene_named_for_its_template(db: Session, tmp_path: Path) -> None:
    seed_page_row(db, "/", template="home", content_json={"sections": [BANNER]})

    home = scene_pages_db(db, tmp_path)[0]

    assert home.scenes[0] == Scene("Banner of pieces · Names appear when a piece is pointed at", "s1")


def test_the_home_ends_with_its_footer(db: Session, tmp_path: Path) -> None:
    seed_page_row(db, "/", template="home", content_json={"sections": [BANNER]})

    assert scene_pages_db(db, tmp_path)[0].scenes[-1] == Scene("Footer", FOOTER)


def test_a_page_without_sections_is_one_scene(db: Session, tmp_path: Path) -> None:
    seed_page_row(db, "/about", content_json={})

    assert scene_pages_db(db, tmp_path)[0].scenes == [Scene("Page", PAGE_TOP)]


def test_only_the_first_two_store_pages_and_one_piece_are_taken(db: Session, tmp_path: Path) -> None:
    for path in ("/work", "/work/rings", "/work/necklaces"):
        seed_page_row(db, path, template="media", content_json={"display": {"layout_variant": "flow"}})
    folder = _build(tmp_path, "/work/necklaces", "/work/necklaces/silver-chain")

    pages = scene_pages_db(db, folder)

    assert [page.path for page in pages] == ["/work", "/work/necklaces", "/work/necklaces/silver-chain/"]
    assert pages[0].scenes == [Scene("Store page · flow", PAGE_TOP)]


def test_unpublished_pages_are_left_out(db: Session, tmp_path: Path) -> None:
    seed_page_row(db, "/draft", published=False)

    assert scene_pages_db(db, tmp_path) == []


def test_only_takes_that_pages_sections_and_no_footer(db: Session, tmp_path: Path) -> None:
    seed_page_row(db, "/", template="home", content_json={"sections": [BANNER]})
    seed_page_row(db, "/scene-catalog", content_json={"sections": [BANNER]})

    pages = scene_pages_db(db, tmp_path, only="/scene-catalog")

    assert [page.path for page in pages] == ["/scene-catalog"]
    assert [scene.target for scene in pages[0].scenes] == ["s1"]
