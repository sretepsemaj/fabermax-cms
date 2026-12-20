import pytest
from pydantic import ValidationError

from app.schemas.page_content.slot_section import SlotSection


@pytest.mark.parametrize("key,allowed", [
    ("picture_size", ("half", "larger")), ("picture_side", ("left", "right")),
    ("words_align", ("left", "center")), ("words_size", ("smaller", "normal", "larger")),
])
def test_only_explicit_story_choices_are_stored(key, allowed):
    story = {"id": "portrait", "type": "slot_section", "layout": "slot_section.feature_split", "content": {}}
    assert key not in SlotSection.model_validate(story).model_dump()["settings"]
    for value in allowed:
        saved = SlotSection.model_validate({**story, "settings": {key: value}}).model_dump()
        assert SlotSection.model_validate(saved).settings[key] == value
    for bad in (None, "", "same", "picture_larger", allowed[0].upper(), allowed[0] + " ", True, 1, [], {}):
        with pytest.raises(ValidationError, match=key):
            SlotSection.model_validate({**story, "settings": {key: bad}})


def test_words_color_accepts_only_complete_hex():
    story = {"id": "colour", "type": "slot_section", "layout": "slot_section.feature_split", "content": {}}
    assert "words_color" not in SlotSection.model_validate(story).settings
    for color in ("#012345", "#aBcDeF"):
        assert SlotSection.model_validate({**story, "settings": {"words_color": color}}).settings["words_color"] == color.lower()
    for bad in (None, False, 0, [], {}, "", "red", "#abc", "#abcdef00", "#abcdeg", "#123456\n", "var(--ink)"):
        with pytest.raises(ValidationError, match="words_color"):
            SlotSection.model_validate({**story, "settings": {"words_color": bad}})
