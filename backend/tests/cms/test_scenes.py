from __future__ import annotations

from app.cms.scenes import SCENES, SKIN_SCENES
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, builtin_layout_list


def test_every_scene_is_a_built_in_template() -> None:
    # DES-ONE-7: only the scenes Picture First draws remain.
    assert len(set(SCENES)) == len(SCENES) == 5
    assert all(key in BUILTIN_LAYOUTS for key in (*SCENES, *SKIN_SCENES))


def test_the_layout_list_marks_the_scenes_and_nothing_else() -> None:
    marked = {layout["key"] for layout in builtin_layout_list() if layout["scene"]}

    assert marked == set(SCENES) | set(SKIN_SCENES)
