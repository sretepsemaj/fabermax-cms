from __future__ import annotations

from typing import Any

from app.cms.starters import STARTERS
from app.services.site_import.apply.specs import ApplySpec, MediaSpec, PageSpec
from app.services.site_import.apply.style_pages import BODY_LIMIT, with_style_pages

SENTENCE = "She painted the high desert every day for twenty years, out in the light and the wind."


def _section(layout: str, values: dict[str, Any]) -> dict[str, Any]:
    return {"id": layout, "type": "slot_section", "layout": layout,
            "settings": {"variant": "left", "heading_level": "h1"}, "content": {"values": values}}


def _about(*sections: dict[str, Any]) -> ApplySpec:
    spec = ApplySpec(media=[
        MediaSpec(key=f"{category}-{number}", image_url="", media_role="media_image", category=category)
        for category in ("mesas", "churches") for number in (1, 2, 3)
    ])
    spec.pages.append(PageSpec(title="About", path="/about", template="content", nav_label="About", nav_order=3,
                               content={"schema": "page.sections.v1", "sections": list(sections)}))
    return spec


def _story() -> dict[str, Any]:
    return _section("slot_section.feature_split", {
        "title": "Mary Silverwood", "photo": {"media": "portrait"},
        "story": "\n\n".join([" ".join([SENTENCE] * 5)] * 2 + [SENTENCE]),
    })


def _told(spec: ApplySpec) -> list[dict[str, Any]]:
    with_style_pages(spec, STARTERS["picture_first"], ["mesas", "churches"])
    return spec.pages[0].content["sections"]


def test_picture_first_tells_the_about_as_scenes() -> None:
    sections = _told(_about(_story()))

    assert sections[0]["layout"] == "slot_section.picture_scenes"
    assert sections[0]["settings"]["heading_level"] == "h1"
    assert sections[0]["content"]["values"]["title"] == "About"


def test_each_scene_is_whole_sentences_within_the_limit() -> None:
    scenes = _told(_about(_story()))[0]["content"]["values"]["sections"]

    assert all(len(scene["body"]) <= BODY_LIMIT and scene["body"].endswith(".") for scene in scenes)
    assert [scene["number"] for scene in scenes] == ["01", "02", "03", "04"]


def test_the_section_heading_and_photo_go_with_its_first_scene() -> None:
    scenes = _told(_about(_story()))[0]["content"]["values"]["sections"]

    assert (scenes[0]["heading"], scenes[0]["image"]) == ("Mary Silverwood", {"media": "portrait"})
    assert "heading" not in scenes[1]


def test_scenes_without_a_photo_show_a_piece_from_each_category_in_turn() -> None:
    scenes = _told(_about(_story()))[0]["content"]["values"]["sections"]

    assert [scene["image"]["media"] for scene in scenes[1:]] == ["mesas-3", "churches-3", "mesas-2"]


def test_words_after_the_fourth_scene_follow_as_text_and_the_cv_stays() -> None:
    more = _section("slot_section.text", {"title": "In her own words", "body": SENTENCE})
    cv = _section("slot_section.faq", {"questions": []})
    sections = _told(_about(_story(), more, cv))

    assert [section["layout"] for section in sections] == [
        "slot_section.picture_scenes", "slot_section.text", "slot_section.text", "slot_section.faq"]
    assert sections[2]["content"]["values"] == {"title": "In her own words", "body": SENTENCE}
    assert "heading_level" not in sections[3]["settings"]


def test_nothing_is_lost_between_the_scenes_and_the_text() -> None:
    story = _story()
    sections = _told(_about(story))
    scenes = " ".join(scene["body"] for scene in sections[0]["content"]["values"]["sections"])
    rest = sections[1]["content"]["values"]["body"]

    assert f"{scenes} {rest}".split() == story["content"]["values"]["story"].split()


def test_a_page_with_too_few_words_keeps_its_sections() -> None:
    text = _section("slot_section.text", {"title": "About", "body": SENTENCE})
    sections = _told(_about(text))

    assert [section["layout"] for section in sections] == ["slot_section.text"]


def test_a_style_without_scenes_keeps_the_about() -> None:
    spec = _about(_story())
    with_style_pages(spec, STARTERS["gallery_jeweler"], ["mesas", "churches"])

    assert spec.pages[0].content["sections"][0]["layout"] == "slot_section.feature_split"
