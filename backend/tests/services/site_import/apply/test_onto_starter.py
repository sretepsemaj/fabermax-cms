from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.starters import STARTERS
from app.models import CmsPage, Media
from app.schemas.site_import import ImportBlock, ImportPlan
from app.services.menu.queries import get_menu_db
from app.services.site_config.style_guide import get_style_guide
from app.services.site_import.apply.onto_starter import build_starter_spec
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.apply.writer import apply_spec
from app.services.site_import.squarespace.reader import read_squarespace_site
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site
from tests.support.helpers.site_import import (
    BASE,
    FixtureFetcher,
    with_second_collection,
)

MAKER = STARTERS["maker_studio"]


def _plan() -> ImportPlan:
    return with_second_collection(read_squarespace_site(BASE, FixtureFetcher()))


def _spec(plan: ImportPlan | None = None) -> ApplySpec:
    return build_starter_spec(plan or _plan(), MAKER, site_name="Studio Example", collection="jewelry", collection_label="Jewelry")


@pytest.fixture(scope="module")
def spec() -> ApplySpec:
    return _spec()


def _page(spec: ApplySpec, path: str):
    return next(page for page in spec.pages if page.path == path)


def test_shop_collections_become_categories_of_one_collection(spec: ApplySpec) -> None:
    pieces = [media for media in spec.media if media.category]
    assert {(m.collection, m.category) for m in pieces} == {("jewelry", "rings"), ("jewelry", "bracelets")}


def test_sold_pieces_say_sold_and_carry_no_tag(spec: ApplySpec) -> None:
    sold = [media for media in spec.media if media.price == "Sold"]
    assert sold and all(media.tags == [] for media in sold)


def test_each_category_has_a_gallery_under_the_collection_grouped_in_the_menu(spec: ApplySpec) -> None:
    galleries = [page.path for page in spec.pages if page.template == "media"]
    # A photo gallery of the old site (/welcome) stays its own gallery.
    assert galleries == ["/jewelry", "/jewelry/rings", "/jewelry/bracelets", "/welcome"]
    assert spec.menu_group is not None and spec.menu_group.label == "Jewelry"
    assert spec.menu_group.paths == ["/jewelry/rings", "/jewelry/bracelets"]


def test_home_is_made_of_the_starters_templates(spec: ApplySpec) -> None:
    layouts = [section["layout"] for section in _page(spec, "/").content["sections"]]
    assert layouts[:2] == ["slot_section.hero", "slot_section.collection_showcase"]
    assert "slot_section.collections" in layouts


def test_the_collection_cards_lead_to_each_category_with_one_of_its_pieces(spec: ApplySpec) -> None:
    home = _page(spec, "/").content["sections"]
    cards = next(s for s in home if s["layout"] == "slot_section.collections")["content"]["values"]["collections"]
    assert [card["link"]["href"] for card in cards] == ["/jewelry/rings", "/jewelry/bracelets"]
    assert all(card["photo"]["media"].startswith(("rings-", "bracelets-")) for card in cards)


# The Gallery & Jeweler starter: a banner home, store pages in the Drawer layout.

GALLERY = STARTERS["gallery_jeweler"]


@pytest.fixture(scope="module")
def gallery_spec() -> ApplySpec:
    return build_starter_spec(_plan(), GALLERY, site_name="Studio Example", collection="jewelry", collection_label="Jewelry")


def test_a_banner_starter_home_is_two_rows_of_pieces_and_no_words(gallery_spec: ApplySpec) -> None:
    home = _page(gallery_spec, "/").content["sections"]

    assert [(s["layout"], s["settings"]["variant"]) for s in home] == [
        ("slot_section.piece_banner", "names_on_hover"), ("slot_section.piece_banner", "names_on_hover_right"),
    ]
    assert [s["content"]["values"]["pieces"] for s in home] == [
        {"collection": "jewelry", "category": None, "limit": 12},
        {"collection": "jewelry", "category": None, "limit": 12, "offset": 12},
    ]


def test_the_banner_homes_hidden_heading_is_the_sites_name(gallery_spec: ApplySpec) -> None:
    first = _page(gallery_spec, "/").content["sections"][0]

    assert (first["content"]["values"]["title"], first["settings"]["heading_level"]) == ("Studio Example", "h1")


def test_store_pages_take_the_starters_gallery_layout(gallery_spec: ApplySpec, spec: ApplySpec) -> None:
    layouts = {page.content["display"]["layout_variant"] for page in gallery_spec.pages if page.template == "media"}
    maker = {page.content["display"]["layout_variant"] for page in spec.pages if page.template == "media"}

    assert (layouts, maker) == ({"drawer"}, {"grid"})



# The Gallery flow starter: a home fading through categories then pieces, store pages in Flow.

FLOW = STARTERS["gallery_flow"]


@pytest.fixture(scope="module")
def flow_spec() -> ApplySpec:
    return build_starter_spec(_plan(), FLOW, site_name="Studio Example", collection="jewelry", collection_label="Jewelry")


def test_a_gallery_flow_home_fades_through_categories_then_pieces(flow_spec: ApplySpec) -> None:
    home = _page(flow_spec, "/").content["sections"]

    assert [(s["layout"], s["content"]["values"]["pieces"]) for s in home] == [
        ("slot_section.scroll_collection", {"collection": "jewelry", "category": None, "limit": 8, "show": "categories"}),
        ("slot_section.scroll_collection", {"collection": "jewelry", "category": None, "limit": 8}),
    ]


def test_a_gallery_flow_homes_pieces_lead_to_the_whole_collection(flow_spec: ApplySpec) -> None:
    pieces = _page(flow_spec, "/").content["sections"][1]["content"]["values"]

    assert pieces["action"]["href"] == "/jewelry"


def test_gallery_flow_store_pages_fade_piece_to_piece(flow_spec: ApplySpec) -> None:
    assert {page.content["display"]["layout_variant"] for page in flow_spec.pages if page.template == "media"} == {"flow"}


def test_an_artworks_grid_names_its_medium() -> None:
    basic = build_starter_spec(_plan(), STARTERS["gallery_basic"], site_name="Studio Example", collection="jewelry",
                               collection_label="Jewelry")

    assert {(page.content["display"]["layout_variant"], page.content["display"]["show_materials"])
            for page in basic.pages if page.template == "media"} == {("grid", True)}


def test_a_flow_pieces_name_comes_with_its_medium(flow_spec: ApplySpec, spec: ApplySpec) -> None:
    flow = {page.content["display"]["show_materials"] for page in flow_spec.pages if page.template == "media"}
    grid = {page.content["display"]["show_materials"] for page in spec.pages if page.template == "media"}

    assert (flow, grid) == ({True}, {False})

def test_text_pages_are_made_of_template_sections(spec: ApplySpec) -> None:
    sections = _page(spec, "/about").content["sections"]
    assert sections and all(section["type"] == "slot_section" for section in sections)


def test_starter_pages_with_nothing_to_fill_them_are_not_made(spec: ApplySpec) -> None:
    assert "/commissions" not in {page.path for page in spec.pages}
    assert any("Commissions" in note for note in spec.notes)


def test_text_too_long_for_its_field_is_shortened_and_noted() -> None:
    plan = _plan()
    home = next(page for page in plan.pages if page.kind == "home")
    home.blocks.insert(0, ImportBlock(type="paragraph", text="A sentence that goes on. " * 30))
    spec = _spec(plan)
    hero = _page(spec, "/").content["sections"][0]["content"]["values"]
    assert len(hero["intro"]) <= 300 and hero["intro"].endswith(".")
    assert any(note.startswith("Home: the text was longer") for note in spec.notes)


@pytest.fixture
def applied(db: Session) -> int:
    site_id = create_new_site(db, name="Studio Example").id
    with use_site(site_id):
        apply_spec(db, _spec(), FixtureFetcher())
    return site_id


def test_every_page_saves_through_the_page_checks(db: Session, applied: int) -> None:
    pages = {page.path for page in db.execute(select(CmsPage).where(CmsPage.site_id == applied)).scalars()}
    assert {"/", "/jewelry", "/jewelry/rings", "/jewelry/bracelets", "/about", "/contact"} <= pages


def test_pieces_get_addresses_under_their_category(db: Session, applied: int) -> None:
    rows = db.execute(select(Media).where(Media.site_id == applied, Media.category == "rings")).scalars().all()
    assert rows and all(row.collection == "jewelry" and row.slug for row in rows)


def test_the_menu_groups_the_categories_under_the_collection(db: Session, applied: int) -> None:
    with use_site(applied):
        menu = get_menu_db(db)
    jewelry = next(item for item in menu.items if item.label == "Jewelry")
    assert [child.label for child in jewelry.children] == ["Rings", "Bracelets"]


def test_the_starters_style_guide_is_set(db: Session, applied: int) -> None:
    with use_site(applied):
        assert get_style_guide(db).style_guide == MAKER.style_guide


def test_lines_that_were_only_a_link_label_are_not_used_as_words() -> None:
    plan = _plan()
    home = next(page for page in plan.pages if page.kind == "home")
    home.blocks.insert(0, ImportBlock(type="paragraph", text="PLEASE CLICK HERE"))
    hero = _page(_spec(plan), "/").content["sections"][0]["content"]["values"]
    assert hero.get("intro") != "PLEASE CLICK HERE"


def test_a_pieces_size_moves_from_its_title_to_its_description() -> None:
    plan = _plan()
    product = plan.collections[0].products[0]
    product.title, product.description = "Coral, Pewter (Red) - 18 inches", "Hand strung."
    piece = next(media for media in _spec(plan).media if media.key == f"rings-{product.sort_order}")
    assert (piece.title, piece.description) == ("Coral, Pewter (Red)", "Size: 18 inches\n\nHand strung.")


def test_a_menu_name_other_than_the_address_groups_under_the_collection_page(db: Session) -> None:
    site_id = create_new_site(db, name="Studio Example").id
    spec = build_starter_spec(_plan(), MAKER, site_name="Studio Example", collection="jewelry", collection_label="Shop")
    with use_site(site_id):
        apply_spec(db, spec, FixtureFetcher())
        menu = get_menu_db(db)
    shop = next(item for item in menu.items if item.label == "Shop")
    assert shop.path == "/jewelry"
    assert [child.label for child in shop.children] == ["Rings", "Bracelets"]
