from __future__ import annotations

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.samples import sample_values

FAQ = BUILTIN_LAYOUTS["slot_section.faq"]


def test_long_words_run_text_long_and_rich_text_to_paragraphs() -> None:
    short = sample_values(FAQ, None, "")
    long = sample_values(FAQ, None, "", long_words=True)
    assert len(long["title"]) >= 90 > len(short["title"])
    assert long["questions"][0]["answer"].count("\n\n") >= 2


def test_long_words_make_lists_longer() -> None:
    assert len(sample_values(FAQ, None, "", long_words=True)["questions"]) == len(sample_values(FAQ, None, "")["questions"]) + 2


def test_long_words_stay_within_what_a_text_slot_holds() -> None:
    for layout in BUILTIN_LAYOUTS.values():
        values = sample_values(layout, None, "", long_words=True)
        assert all(len(value) <= 300 for name, value in values.items() if isinstance(value, str) and name == "title")
