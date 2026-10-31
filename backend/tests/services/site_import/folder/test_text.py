from __future__ import annotations

from app.services.site_import.folder.text import page_words


def test_a_short_first_line_is_the_heading_and_the_rest_are_paragraphs() -> None:
    words = page_words("Artist Statement\n\nI make art.\n\nIn series.")
    assert [(block.type, block.text) for block in words.blocks] == [
        ("heading", "Artist Statement"), ("paragraph", "I make art."), ("paragraph", "In series."),
    ]


def test_logins_and_passwords_are_left_out() -> None:
    words = page_words("I make art.\n\nSecr3tWord!\n\nsome-pass-1 me@example.com\n\nAbc12345")
    assert [block.text for block in words.blocks] == ["I make art."]
    assert words.left_out == 3
    assert words.emails == []


def test_a_contact_page_keeps_its_email_without_showing_it_as_words() -> None:
    words = page_words("me2@example.com", keep_emails=True)
    assert words.emails == ["me2@example.com"]
    assert words.blocks == []
    assert words.left_out == 0
