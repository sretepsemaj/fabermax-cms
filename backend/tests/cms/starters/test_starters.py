from __future__ import annotations

import pytest

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.starters import STARTERS
from app.services.site_profile._site_profile_types import (
    get_site_profile_type_definition,
)

SECTIONED = {"home", "content", "contact"}


@pytest.mark.parametrize("key", sorted(STARTERS))
def test_every_recipe_uses_real_templates_in_looks_they_have(key: str) -> None:
    wrong = [
        (page.path, item.layout, item.variant)
        for page in STARTERS[key].pages
        for item in page.sections
        if item.layout not in BUILTIN_LAYOUTS or item.variant not in {v.key for v in BUILTIN_LAYOUTS[item.layout].variants}
    ]
    assert wrong == []


@pytest.mark.parametrize("key", sorted(STARTERS))
def test_only_pages_that_take_sections_have_them(key: str) -> None:
    assert [page.path for page in STARTERS[key].pages if page.sections and page.template not in SECTIONED] == []


@pytest.mark.parametrize("key", sorted(STARTERS))
def test_each_starter_is_for_a_known_business_type(key: str) -> None:
    assert get_site_profile_type_definition(STARTERS[key].site_profile_type) is not None
