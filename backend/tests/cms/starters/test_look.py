from __future__ import annotations

import pytest

from app.cms.design_families import DESIGN_FAMILIES
from app.cms.starters import STARTERS

STYLED = sorted(key for key, starter in STARTERS.items() if starter.look is not None)


@pytest.mark.parametrize("key", STYLED)
def test_a_styles_skin_is_a_design_family(key: str) -> None:
    look = STARTERS[key].look
    assert look is not None and look.skin in DESIGN_FAMILIES


def test_a_styles_look_is_read_by_its_older_names() -> None:
    flow = STARTERS["gallery_flow"]

    assert (flow.family_key, flow.gallery_layout, flow.pictures, flow.footer_tone, flow.pace) == (
        "gallery_atelier", "flow", "whole", "page", "lively")


def test_a_style_without_a_look_keeps_the_sites_design() -> None:
    plain = next(starter for starter in STARTERS.values() if starter.look is None)

    assert (plain.family_key, plain.gallery_layout, plain.pictures, plain.footer_tone, plain.pace) == (None, "grid", None, None, None)
