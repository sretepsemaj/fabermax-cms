from __future__ import annotations

from typing import get_args

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, CUSTOM_LAYOUT
from app.schemas.page_content.slot_section import SlotLayoutKey


def test_a_saved_section_may_use_every_built_in_template_and_no_other() -> None:
    assert set(get_args(SlotLayoutKey)) == {CUSTOM_LAYOUT, *BUILTIN_LAYOUTS}
