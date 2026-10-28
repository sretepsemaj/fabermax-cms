from __future__ import annotations

import pytest

from app.schemas.site_import import ImportPlan, ImportProduct
from app.services.site_import.apply.mapping import (
    build_apply_spec,
    page_path,
    price_text,
)
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import (
    BASE,
    FixtureFetcher,
    with_second_collection,
)


@pytest.fixture(scope="module")
def plan() -> ImportPlan:
    return read_squarespace_site(BASE, FixtureFetcher())


@pytest.fixture
def spec(plan: ImportPlan) -> ApplySpec:
    return build_apply_spec(plan, site_name="Studio Example", contact_email="hello@studio.example")


def _sections(spec: ApplySpec, path: str) -> list[dict]:
    return next(page for page in spec.pages if page.path == path).content["sections"]


@pytest.mark.parametrize(
    ("price", "currency", "sold_out", "shown"),
    [
        ("50.00", "USD", False, "$50"),
        ("19.50", "USD", False, "$19.50"),
        ("20.00", "EUR", False, "€20"),
        ("20.00", "CHF", False, "20 CHF"),
        ("195.00", "USD", True, "Sold"),
        ("0.00", "USD", False, None),
        (None, None, False, None),
    ],
)
def test_price_text(price: str | None, currency: str | None, sold_out: bool, shown: str | None) -> None:
    product = ImportProduct(source_url="", path="", title="Ring", price=price, currency=currency, sold_out=sold_out)

    assert price_text(product) == shown


@pytest.mark.parametrize(
    ("path", "title", "kept"),
    [
        ("/about", "About", "/about"),
        ("/new-page-1", "The Tagua Nut Story", "/the-tagua-nut-story"),
        ("/page", "Studio", "/studio"),
        ("/bracelets-1", "Bracelets", "/bracelets"),
        ("/tagua-line", "Tagua Line", "/tagua-line"),
        ("/rings-2024", "Rings", "/rings-2024"),
    ],
)
def test_page_path_keeps_real_addresses_and_fixes_made_up_ones(path: str, title: str, kept: str) -> None:
    assert page_path(path, title) == kept


def test_pages_come_in_menu_order(spec: ApplySpec) -> None:
    assert [(page.path, page.template, page.nav_order) for page in spec.pages] == [
        ("/", "home", None),
        ("/rings", "media", 1),
        ("/welcome", "media", 2),
        ("/about", "content", 3),
        ("/contact", "contact", 4),
    ]


def test_home_stays_out_of_the_menu(spec: ApplySpec) -> None:
    home = next(page for page in spec.pages if page.path == "/")

    assert (home.show_in_nav, home.nav_label) == (False, None)


def test_home_has_the_site_name_first_image_and_a_button_to_the_first_collection(spec: ApplySpec) -> None:
    hero = _sections(spec, "/")[0]["content"]

    assert hero["headline"] == "Studio Example"
    assert hero["image"] == {"media": "home-1"}
    assert hero["primary_action"]["href"] == "/rings"


def test_home_links_to_other_sites_become_sections(spec: ApplySpec) -> None:
    links = [section["content"]["action"]["href"] for section in _sections(spec, "/")[1:]]

    assert links == ["http://www.otherstudio.example"]


def test_a_text_page_gets_a_section_per_heading(spec: ApplySpec) -> None:
    sections = _sections(spec, "/about")

    assert sections[0]["content"]["headline"] == "About"
    assert sections[1]["content"] == {"heading": "Biography", "body": "I grew up in Nebraska. I make rings."}


def test_the_contact_page_uses_the_given_email_and_the_phone_found(spec: ApplySpec) -> None:
    details = _sections(spec, "/contact")[1]["content"]

    assert (details["email"], details["phone"]) == ("hello@studio.example", "505-555-0134")


def test_a_contact_page_without_any_email_is_noted(plan: ImportPlan) -> None:
    spec = build_apply_spec(plan, site_name="Studio Example")

    assert any("no email address" in note for note in spec.notes)


def test_a_collection_page_shows_its_own_collection_with_prices(spec: ApplySpec) -> None:
    content = next(page for page in spec.pages if page.path == "/rings").content

    assert content["source"]["collection"] == "rings"
    assert content["display"]["show_price"] is True


def test_each_product_becomes_one_image_with_its_price(spec: ApplySpec) -> None:
    rings = [(m.title, m.price, m.collection, m.tags) for m in spec.media if m.collection == "rings"]

    assert rings == [
        ("Silver Band", "$50", "rings", []),
        ("Gold Band", "Sold", "rings", ["sold"]),
        ("Hidden Ring", "$80", "rings", []),
    ]


def test_extra_product_photos_are_noted(spec: ApplySpec) -> None:
    assert any("1 extra product photo" in note for note in spec.notes)


def test_a_photo_gallery_files_its_images_under_its_own_address(spec: ApplySpec) -> None:
    gallery = [media for media in spec.media if media.collection == "welcome"]

    assert [media.image_url for media in gallery] == ["https://images.example/g1.jpg", "https://images.example/g2.jpg"]
    assert next(page for page in spec.pages if page.path == "/welcome").content["display"]["show_price"] is False


def test_products_are_filed_under_pieces_so_each_opens_its_own_page(spec: ApplySpec) -> None:
    assert {media.category for media in spec.media if media.collection == "rings"} == {"pieces"}


def test_gallery_photos_stay_without_a_category(spec: ApplySpec) -> None:
    assert {media.category for media in spec.media if media.collection == "welcome"} == {None}


def test_one_collection_stays_on_its_own_in_the_menu(spec: ApplySpec) -> None:
    assert spec.menu_group is None


def test_two_collections_go_under_collections_in_the_menu(plan: ImportPlan) -> None:
    spec = build_apply_spec(with_second_collection(plan), site_name="Studio Example")

    assert spec.menu_group is not None
    assert (spec.menu_group.label, spec.menu_group.paths) == ("Collections", ["/rings", "/bracelets"])


def test_the_review_is_asked_to_name_the_collections_group(plan: ImportPlan) -> None:
    spec = build_apply_spec(with_second_collection(plan), site_name="Studio Example")

    assert any(note.startswith("Name this menu group: 'Collections' holds Rings, Bracelets") for note in spec.notes)


def test_a_product_without_a_title_is_untitled_and_noted(plan: ImportPlan) -> None:
    untitled = plan.model_copy(deep=True)
    untitled.collections[0].products[0].title = ""

    spec = build_apply_spec(untitled, site_name="Studio Example")

    assert spec.media[[m.collection for m in spec.media].index("rings")].title == "Untitled"
    assert any("1 product(s) had no title" in note and "/rings/silver-band" in note for note in spec.notes)
