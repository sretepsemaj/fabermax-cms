from __future__ import annotations

import pytest

from app.services.site_import.squarespace.sitemap import sitemap_paths, split_sections
from tests.support.helpers.site_import import SQUARESPACE


def test_sitemap_gives_each_path_once_in_order() -> None:
    paths = sitemap_paths((SQUARESPACE / "sitemap.xml").read_text())

    assert paths[:4] == ["/welcome", "/about", "/contact", "/rings"]


def test_item_paths_are_grouped_under_their_page() -> None:
    top, children = split_sections(["/", "/about", "/rings", "/rings/a", "/rings/b"])

    assert top == ["/", "/about", "/rings"]
    assert children == {"/rings": ["/rings/a", "/rings/b"]}


def test_a_broken_sitemap_is_a_clear_error() -> None:
    with pytest.raises(ValueError, match="not a sitemap"):
        sitemap_paths("<oops")
