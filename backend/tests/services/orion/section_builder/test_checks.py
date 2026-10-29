from __future__ import annotations

import json

import pytest

from app.services.orion.section_builder.checks import Refused, checked_section
from tests.support.payloads.section_builder import PIECE_PATH, answer


def _check(**changes: object) -> dict:
    return checked_section(answer(**changes), section_id="sec_test", image_paths={PIECE_PATH})


def test_a_good_answer_becomes_a_compiled_custom_section() -> None:
    section = _check()
    assert section["layout"] == "slot_section.custom"
    assert [slot["name"] for slot in section["content"]["slots"]] == ["photo", "title", "story"]
    assert section["content"]["scoped_css"].startswith('[data-slot-section="sec_test"] .story')


def test_values_that_are_not_json_are_refused() -> None:
    with pytest.raises(Refused, match="not valid JSON"):
        _check(values_json="{title: Blue}")


def test_values_for_slots_the_layout_lacks_are_refused() -> None:
    with pytest.raises(Refused, match="does not have: price"):
        _check(values_json=json.dumps({"title": "Blue", "price": "$80"}))


def test_an_image_that_was_not_given_is_refused() -> None:
    photo = {"source": "path", "path": "/media/images/other.webp", "alt": "Another necklace"}
    with pytest.raises(Refused, match="only the images given"):
        _check(values_json=json.dumps({"photo": photo}))


def test_a_layout_error_names_the_problem() -> None:
    with pytest.raises(Refused, match="<script> is not allowed"):
        _check(source="<section><script></script></section>")


def test_a_raw_color_in_the_css_is_refused() -> None:
    with pytest.raises(Refused, match="theme color"):
        _check(css=".story { color: #ff0000; }")


def test_images_are_asked_for_by_path_and_description_only() -> None:
    photo = _check()["content"]["values"]["photo"]
    assert (photo["source"], photo["path"]) == ("path", PIECE_PATH)


def test_images_inside_list_items_get_their_source_too() -> None:
    source = '<ul data-slot="pieces" data-kind="list"><li><img data-slot="photo" data-kind="image"></li></ul>'
    values = {"pieces": [{"photo": {"path": PIECE_PATH, "alt": "A necklace"}}]}
    section = _check(source=source, css="", values_json=json.dumps(values))
    assert section["content"]["values"]["pieces"][0]["photo"]["source"] == "path"


def test_a_made_up_fm_class_is_refused() -> None:
    with pytest.raises(Refused, match="rename fm-story"):
        _check(source='<section class="fm-story"><h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2></section>')
