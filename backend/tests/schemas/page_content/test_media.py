from __future__ import annotations

from typing import get_args

import pytest
from pydantic import ValidationError

from app.schemas.page_content import MediaPageContent, MediaPageRole
from app.services.site_profile._vocabulary import ALLOWED_SITE_PROFILE_MEDIA_ROLES


def test_media_page_roles_match_the_media_role_vocabulary() -> None:
    assert list(get_args(MediaPageRole)) == ALLOWED_SITE_PROFILE_MEDIA_ROLES


def test_media_page_content_accepts_boolean_strings() -> None:
    content = MediaPageContent.model_validate({"display": {"show_title": "false"}})

    assert content.display.show_title is False


def test_media_page_link_rejects_mixed_link_shapes() -> None:
    with pytest.raises(ValidationError):
        MediaPageContent.model_validate({"links": [{"label": "x", "url": "/a", "href": "/b"}]})
