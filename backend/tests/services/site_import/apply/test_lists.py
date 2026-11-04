from __future__ import annotations

from typing import Any

from app.services.site_import.apply.lists import fold_lists

LIST = "2011 Desert Shadows, Santa Fe\n\n2010 One Woman Show, Santa Fe\n\n2009 One Woman Show, Santa Fe"
PROSE = "After decades of painting the golden hills of Sonoma County, I was ready to find new motifs. " * 3


def _text(number: int, title: str, body: str) -> dict[str, Any]:
    return {"id": f"s{number}", "type": "slot_section", "layout": "slot_section.text",
            "settings": {"variant": "left"}, "content": {"values": {"title": title, "body": body}}}


def test_three_titled_lists_in_a_row_fold_into_one_section() -> None:
    sections = [_text(1, "Honors", LIST), _text(2, "Solo exhibitions", LIST), _text(3, "Collections", LIST)]

    folded = fold_lists(sections)

    assert [section["layout"] for section in folded] == ["slot_section.faq"]
    questions = folded[0]["content"]["values"]["questions"]
    assert [item["question"] for item in questions] == ["Honors", "Solo exhibitions", "Collections"]
    assert questions[0]["answer"] == LIST


def test_the_folded_section_keeps_the_first_lists_id() -> None:
    sections = [_text(4, "Honors", LIST), _text(5, "Shows", LIST), _text(6, "Books", LIST)]

    assert fold_lists(sections)[0]["id"] == "s4"


def test_two_lists_stay_as_they_are() -> None:
    sections = [_text(1, "Honors", LIST), _text(2, "Shows", LIST)]

    assert fold_lists(sections) == sections


def test_prose_is_not_a_list_and_breaks_a_run() -> None:
    sections = [_text(1, "Honors", LIST), _text(2, "In her own words", PROSE), _text(3, "Shows", LIST), _text(4, "Books", LIST)]

    assert [section["layout"] for section in fold_lists(sections)] == ["slot_section.text"] * 4


def test_sections_around_a_run_keep_their_places() -> None:
    story = {"id": "a", "type": "slot_section", "layout": "slot_section.feature_split", "content": {"values": {}}}
    sections = [story, _text(1, "Honors", LIST), _text(2, "Shows", LIST), _text(3, "Books", LIST), _text(4, "Words", PROSE)]

    assert [section["id"] for section in fold_lists(sections)] == ["a", "s1", "s4"]
