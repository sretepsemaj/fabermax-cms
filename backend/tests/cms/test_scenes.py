from __future__ import annotations

import pytest

from app.cms.scenes import SCENES, SKIN_SCENES, is_scene
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, builtin_layout_list
from app.cms.starters import STARTERS


def test_there_are_ten_scenes_each_a_built_in_template() -> None:
    assert len(set(SCENES)) == 10
    assert all(key in BUILTIN_LAYOUTS for key in SCENES)


def test_the_layout_list_marks_the_scenes_and_nothing_else() -> None:
    marked = {layout["key"] for layout in builtin_layout_list() if layout["scene"]}

    assert marked == set(SCENES) | set(SKIN_SCENES)


@pytest.mark.parametrize("style", ["gallery_flow", "gallery_jeweler"])
def test_a_gallery_style_is_built_from_scenes_only(style: str) -> None:
    layouts = {section.layout for page in STARTERS[style].pages for section in page.sections}

    assert all(is_scene(layout) for layout in layouts), sorted(layout for layout in layouts if not is_scene(layout))
