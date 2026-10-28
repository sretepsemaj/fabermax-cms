from __future__ import annotations

from app.services.site_import.preview import preview_lines
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import BASE, FixtureFetcher


def test_preview_counts_pages_products_and_images() -> None:
    lines = preview_lines(read_squarespace_site(BASE, FixtureFetcher()))

    assert lines[1] == "4 pages, 1 product collections, 3 products, 7 images"


def test_preview_shows_a_cleaned_collection_title_and_sold_out_count() -> None:
    text = "\n".join(preview_lines(read_squarespace_site(BASE, FixtureFetcher())))

    assert "'Rings' (was 'Rings - CODE: SPRING to apply 20% discount at checkout.'): 3 products, 1 sold out" in text


def test_preview_lists_the_readers_notes() -> None:
    lines = preview_lines(read_squarespace_site(BASE, FixtureFetcher()))

    assert "Notes:" in lines
    assert any("/journal" in line for line in lines)
