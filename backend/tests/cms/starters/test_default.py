from __future__ import annotations

from app.cms.starters import DEFAULT_STARTER, STARTERS


def test_imports_use_gallery_flow_unless_another_style_is_named() -> None:
    assert DEFAULT_STARTER == "gallery_flow"


def test_gallery_flow_tells_its_about_in_picture_scenes() -> None:
    about = next(page for page in STARTERS[DEFAULT_STARTER].pages if page.path == "/about")

    assert [section.layout for section in about.sections] == ["slot_section.picture_scenes"]


def test_gallery_basic_wears_gallery_flows_skin_with_a_grid_and_gentle_motion() -> None:
    basic, flow = STARTERS["gallery_basic"].look, STARTERS["gallery_flow"].look

    assert basic is not None and flow is not None
    assert (basic.skin, basic.store, basic.pace) == (flow.skin, "grid", "subtle")
