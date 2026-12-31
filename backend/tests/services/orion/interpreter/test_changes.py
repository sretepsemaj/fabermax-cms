from __future__ import annotations

import pytest

from app.services.orion.interpreter.changes import Refused, apply_answer
from app.services.orion.interpreter.context import Refs
from tests.support.payloads.interpreter import (
    new_section,
    page_answer,
    page_sections,
    slot_section,
)


def _refs() -> Refs:
    sections = page_sections()
    return Refs(
        sections={f"s{number}": section for number, section in enumerate(sections, start=1)},
        images={"m1": {"file_path": "/media/sites/x/images/home/webp/seed.webp", "thumb_path": "", "alt_text": "A tagua seed", "title": "Seed"}},
        pages={"/", "/about", "/contact"},
        collections={"jewelry": ["necklaces"]},
    )


def test_a_look_change_and_a_move_keep_the_sections_words() -> None:
    sections, changes = apply_answer(page_answer(), _refs())
    assert [section["id"] for section in sections] == ["sec_story", "sec_intro", "sec_cta"]
    assert sections[0]["settings"] == {"variant": "photo_right"}
    assert sections[0]["content"]["values"] == {"title": "Why tagua", "story": "Tagua grows wild."}
    assert changes == ["New look for Story: photo and words \u201cWhy tagua\u201d (photo on the right).", "Changed the order of the sections."]


def test_sections_left_out_of_the_order_are_removed() -> None:
    sections, changes = apply_answer(page_answer(order=["s1", "s2"], updates=[]), _refs())
    assert [section["id"] for section in sections] == ["sec_intro", "sec_story"]
    assert changes == ["Removed Call to action “Get in touch”."]


def test_untouched_sections_come_back_exactly_as_sent() -> None:
    refs = _refs()
    sections, _ = apply_answer(page_answer(), refs)
    assert sections[1] is refs.sections["s1"]


def test_a_new_section_is_filled_with_a_photo_by_id() -> None:
    answer = page_answer(order=["s1", "n1", "s2", "s3"], updates=[], new_sections=[
        new_section("n1", "feature_split", "photo_left", {"title": "Every seed is different.", "photo": {"image": "m1"}}),
    ])
    sections, changes = apply_answer(answer, _refs())
    added = sections[1]
    assert added["layout"] == "slot_section.feature_split" and added["id"].startswith("sec_")
    assert added["content"]["values"]["photo"]["path"] == "/media/sites/x/images/home/webp/seed.webp"
    assert changes == ["Added Story: photo and words \u201cEvery seed is different.\u201d."]


def test_a_changed_template_keeps_its_values_and_carries_others_over_by_slot() -> None:
    swap = {"ref": "s2", "template": "text", "variant": "", "values_json": '{"body": {"from": "story"}}'}
    sections, _ = apply_answer(page_answer(order=["s1", "s2", "s3"], updates=[swap]), _refs())
    assert sections[1]["layout"] == "slot_section.text"
    assert sections[1]["content"]["values"] == {"title": "Why tagua", "body": "Tagua grows wild."}


def test_null_clears_a_slot() -> None:
    answer = page_answer(updates=[{"ref": "s2", "template": "", "variant": "", "values_json": '{"story": null}'}])
    sections, _ = apply_answer(answer, _refs())
    assert sections[0]["content"]["values"] == {"title": "Why tagua"}


@pytest.mark.parametrize(("answer", "problem"), [
    (page_answer(order=["s1", "s9"]), "do not exist: s9"),
    (page_answer(order=["s1", "s1"]), "twice: s1"),
    (page_answer(order=[]), "order is empty"),
    (page_answer(updates=[{"ref": "s2", "template": "", "variant": "sideways", "values_json": "{}"}]), "no look 'sideways'"),
    (page_answer(updates=[{"ref": "s2", "template": "carousel", "variant": "", "values_json": "{}"}]), "no template 'carousel'"),
    (page_answer(updates=[{"ref": "s2", "template": "", "variant": "", "values_json": '{"photo": {"image": "m7"}}'}]), "no image 'm7'"),
    (page_answer(updates=[{"ref": "s2", "template": "", "variant": "", "values_json": '{"action": {"label": "Shop", "href": "/shop"}}'}]), "/shop is not a page"),
    (page_answer(updates=[{"ref": "s2", "template": "", "variant": "", "values_json": '{"subtitle": "x"}'}]), "no slot called subtitle"),
    (page_answer(updates=[{"ref": "s2", "template": "", "variant": "", "values_json": '{"title": "' + "x" * 301 + '"}'}]), "at most 300"),
])
def test_answers_that_cannot_be_carried_out_are_refused_with_the_reason(answer: dict, problem: str) -> None:
    with pytest.raises(Refused, match=problem):
        apply_answer(answer, _refs())


def test_an_older_kind_of_section_can_move_but_not_change() -> None:
    refs = _refs()
    refs.sections["s3"] = {"id": "sec_old", "type": "rich_text", "layout": "rich_text.default", "content": {"heading": "Hi", "body": ""}}
    sections, _ = apply_answer(page_answer(order=["s3", "s1", "s2"], updates=[]), refs)
    assert sections[0]["id"] == "sec_old"
    with pytest.raises(Refused, match="older kind"):
        apply_answer(page_answer(updates=[{"ref": "s3", "template": "", "variant": "", "values_json": "{}"}]), refs)


def test_a_template_change_that_would_lose_content_is_refused() -> None:
    refs = _refs()
    refs.sections["s3"] = slot_section("sec_links", "link_list", "stacked", {
        "title": "Press", "links": [{"link": {"label": "Necklaces", "target_type": "external_url", "page_id": None, "href": "/jewelry/necklaces"}}]})
    swap = {"ref": "s3", "template": "text", "variant": "left", "values_json": "{}"}
    with pytest.raises(Refused, match="no place for its links"):
        apply_answer(page_answer(updates=[swap]), refs)


def test_a_template_change_that_carries_the_content_over_is_fine() -> None:
    refs = _refs()
    refs.sections["s3"] = slot_section("sec_links", "link_list", "stacked", {
        "title": "Press", "links": [{"link": {"label": "Necklaces", "target_type": "external_url", "page_id": None, "href": "/jewelry/necklaces"}}]})
    words = '{"body": "Necklaces, bracelets and earrings.", "links": null}'
    sections, _ = apply_answer(page_answer(updates=[{"ref": "s3", "template": "text", "variant": "left", "values_json": words}]), refs)
    assert sections[2]["layout"] == "slot_section.text"
    assert sections[2]["content"]["values"] == {"title": "Press", "body": "Necklaces, bracelets and earrings."}


def test_content_named_with_null_is_dropped_on_purpose_in_a_template_change() -> None:
    refs = _refs()
    refs.sections["s2"] = slot_section("sec_story", "feature_split", "photo_left", {
        "title": "Why tagua", "story": "Tagua grows wild.",
        "photo": {"source": "path", "path": "/media/sites/x/images/home/webp/seed.webp", "alt": "A seed"}})
    swap = {"ref": "s2", "template": "text", "variant": "", "values_json": '{"body": {"from": "story"}, "photo": null}'}
    sections, _ = apply_answer(page_answer(order=["s1", "s2", "s3"], updates=[swap]), refs)
    assert sections[1]["content"]["values"] == {"title": "Why tagua", "body": "Tagua grows wild."}
