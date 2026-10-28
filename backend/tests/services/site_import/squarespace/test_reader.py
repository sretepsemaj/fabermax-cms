from __future__ import annotations

import pytest

from app.services.site_import.squarespace.reader import (
    read_squarespace_site,
    site_base_url,
)
from tests.support.helpers.site_import import BASE, FixtureFetcher


@pytest.mark.parametrize(
    "address", ["studio.example", "https://studio.example/", "https://Studio.example/about", "  studio.example  "]
)
def test_site_base_url_accepts_what_people_paste(address: str) -> None:
    assert site_base_url(address) == BASE


def test_site_base_url_refuses_what_is_not_a_website() -> None:
    with pytest.raises(ValueError):
        site_base_url("ftp://studio.example")


def test_reader_brings_pages_and_collections_with_the_site_title() -> None:
    plan = read_squarespace_site(BASE, FixtureFetcher())

    assert plan.site_title == "Studio Example"
    assert [page.path for page in plan.pages] == ["/", "/welcome", "/about", "/contact"]
    assert [collection.path for collection in plan.collections] == ["/rings"]


def test_a_product_the_store_page_left_out_is_read_on_its_own() -> None:
    plan = read_squarespace_site(BASE, FixtureFetcher())

    assert [product.title for product in plan.collections[0].products] == ["Silver Band", "Gold Band", "Hidden Ring"]
    assert any("hidden-ring" in note for note in plan.notes)


def test_a_page_that_repeats_the_home_page_is_skipped() -> None:
    plan = read_squarespace_site(BASE, FixtureFetcher())

    assert "/home-copy" not in [page.path for page in plan.pages]
    assert any("/home-copy" in note and "home page" in note for note in plan.notes)


def test_an_unsupported_kind_of_page_is_noted_not_read() -> None:
    plan = read_squarespace_site(BASE, FixtureFetcher())

    assert any("/journal" in note and "blog" in note for note in plan.notes)


def test_a_contact_page_without_an_email_asks_for_one() -> None:
    plan = read_squarespace_site(BASE, FixtureFetcher())

    assert any("/contact" in note and "contact email" in note for note in plan.notes)


def test_a_page_that_fails_to_load_is_noted_and_the_rest_still_read() -> None:
    fetcher = FixtureFetcher(overrides={"/about?format=json": "<html>not json</html>"})

    plan = read_squarespace_site(BASE, fetcher)

    assert "/about" not in [page.path for page in plan.pages]
    assert any("/about" in note and "Squarespace" in note for note in plan.notes)
