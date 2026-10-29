from __future__ import annotations

import pytest

from app.services.site_profile._site_profile_types import (
    infer_site_profile_type_key,
    site_profile_type_pages,
)


@pytest.mark.parametrize("description", [
    "I make handmade jewelry from tagua nut",
    "Abstract collage art and paintings",
    "A small pottery and ceramics studio",
])
def test_makers_and_artists_are_maker_studios(description: str) -> None:
    assert infer_site_profile_type_key(description) == "maker_studio"


def test_a_house_painter_is_still_a_home_service() -> None:
    assert infer_site_profile_type_key("house painter and contractor") == "home_service"


def test_a_maker_studio_starts_with_work_process_and_commissions() -> None:
    pages = {page.path: page.template for page in site_profile_type_pages("maker_studio")}
    assert pages == {"/": "home", "/work": "media", "/about": "content", "/process": "content",
                     "/commissions": "content", "/contact": "contact"}
