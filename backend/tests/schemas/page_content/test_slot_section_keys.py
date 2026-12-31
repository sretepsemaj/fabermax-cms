"""DES-ONE-7: the section library, the saved keys and what Picture First draws are one list."""
from __future__ import annotations

import json
from pathlib import Path
from typing import get_args

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.schemas.page_content.slot_section import SlotLayoutKey

DRAWS = Path(__file__).resolve().parents[3] / "app" / "cms" / "picture_first_draws.json"


def _drawn() -> set[str]:
    rendering = json.loads(DRAWS.read_text())["rendering"]
    return {f"slot_section.{name}" for name in rendering["layouts"]["slot_section"]} | set(rendering["homeLayouts"])


def test_a_saved_section_may_use_every_built_in_template_and_no_other() -> None:
    assert set(get_args(SlotLayoutKey)) == set(BUILTIN_LAYOUTS)


def test_the_library_holds_exactly_the_layouts_picture_first_draws() -> None:
    assert set(BUILTIN_LAYOUTS) == _drawn()
