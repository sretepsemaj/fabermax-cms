from __future__ import annotations

import pytest

from app.services.redirects.paths import site_path


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("https://joycerobins.com/earrings/piece-3-inches", "/earrings/piece-3-inches"),
        ("https://joycerobins.com/earrings/piece/?format=json#top", "/earrings/piece"),
        ("https://joycerobins.com/", "/"),
        ("/about/", "/about"),
        ("about", "/about"),
    ],
)
def test_an_address_becomes_a_site_path(given: str, expected: str) -> None:
    assert site_path(given) == expected


@pytest.mark.parametrize("given", ["", "folder:about", "https://x.com/a/../b"])
def test_something_that_is_not_a_path_gives_none(given: str) -> None:
    assert site_path(given) is None
