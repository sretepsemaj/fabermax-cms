from __future__ import annotations

import json

import pytest

from app.services.site_import.squarespace.products import (
    clean_collection_title,
    read_product,
)
from tests.support.helpers.site_import import BASE, SQUARESPACE


@pytest.fixture
def rings() -> dict:
    return json.loads((SQUARESPACE / "rings.json").read_text())


def test_a_product_keeps_title_price_description_and_images(rings: dict) -> None:
    product = read_product(rings['items'][0], BASE)

    assert (product.title, product.price, product.currency, product.description) == ("Silver Band", "50.00", "USD", "Sterling silver.")
    assert product.image_urls == ["https://images.example/silver.jpg", "https://images.example/silver-side.jpg"]
    assert product.source_url == "https://studio.example/rings/silver-band"


def test_a_product_with_every_variant_out_of_stock_is_sold_out(rings: dict) -> None:
    silver, gold = [read_product(item, BASE) for item in rings['items']]

    assert (silver.sold_out, gold.sold_out) == (False, True)


def test_a_product_without_gallery_images_uses_its_main_image(rings: dict) -> None:
    assert read_product(rings['items'][1], BASE).image_urls == ["https://images.example/gold.jpg"]


@pytest.mark.parametrize(
    ("title", "clean"),
    [
        ("Earrings - CODE: Covid—19 to apply 30% discount at checkout.", "Earrings"),
        ("Bracelets — code: x", "Bracelets"),
        ("Necklaces", "Necklaces"),
        ("Tagua - Line", "Tagua - Line"),
    ],
)
def test_clean_collection_title(title: str, clean: str) -> None:
    assert clean_collection_title(title) == clean
