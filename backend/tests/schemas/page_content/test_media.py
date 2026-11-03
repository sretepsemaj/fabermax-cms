from __future__ import annotations

from typing import get_args

import pytest
from pydantic import ValidationError

from app.schemas.media_vocabulary import MediaRole
from app.schemas.page_content import MediaPageContent, MediaPageRole
from app.services.site_profile._vocabulary import ALLOWED_SITE_PROFILE_MEDIA_ROLES


def test_media_roles_have_one_source() -> None:
    assert MediaPageRole is MediaRole
    assert ALLOWED_SITE_PROFILE_MEDIA_ROLES == list(get_args(MediaRole))


def test_media_page_content_accepts_boolean_strings() -> None:
    content = MediaPageContent.model_validate({"display": {"show_title": "false"}})

    assert content.display.show_title is False


def test_media_page_link_rejects_mixed_link_shapes() -> None:
    with pytest.raises(ValidationError):
        MediaPageContent.model_validate({"links": [{"label": "x", "url": "/a", "href": "/b"}]})


@pytest.mark.parametrize("layout", ["grid", "drawer", "flow"])
def test_media_page_offers_the_grid_drawer_and_flow_layouts(layout: str) -> None:
    content = MediaPageContent.model_validate({"display": {"layout_variant": layout}})

    assert content.display.layout_variant == layout


def test_media_page_refuses_an_unknown_layout() -> None:
    with pytest.raises(ValidationError):
        MediaPageContent.model_validate({"display": {"layout_variant": "carousel"}})
