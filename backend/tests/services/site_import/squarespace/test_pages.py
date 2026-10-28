from __future__ import annotations

import json

from app.services.site_import.squarespace.pages import read_page
from tests.support.helpers.site_import import BASE, SQUARESPACE


def _page(name: str, path: str):
    return read_page(json.loads((SQUARESPACE / name).read_text()), BASE, path=path)


def test_the_root_page_is_home() -> None:
    page = _page("home.json", "/")

    assert (page.kind, page.title) == ("home", "Hello")
    assert [link.href for link in page.links] == ["http://www.otherstudio.example"]


def test_a_gallery_brings_its_images() -> None:
    page = _page("welcome.json", "/welcome")

    assert page.kind == "gallery"
    assert [block.image_url for block in page.blocks] == ["https://images.example/g1.jpg", "https://images.example/g2.jpg"]


def test_a_page_with_a_form_is_the_contact_page_without_the_forms_settings() -> None:
    page = _page("contact.json", "/contact")

    assert page.kind == "contact"
    assert page.phones == ["505-555-0134"]
    assert all("formFieldFormats" not in block.text for block in page.blocks)


def test_a_plain_page_is_text() -> None:
    page = _page("about.json", "/about")

    assert page.kind == "text"
    assert [block.text for block in page.blocks] == ["Biography", "I grew up in Nebraska. I make rings."]
