from __future__ import annotations

from app.services.site_import.html_blocks import find_emails, find_phones, read_blocks


def test_headings_paragraphs_and_images_come_in_reading_order() -> None:
    blocks, _ = read_blocks('<h2>Title</h2><p>First.</p><img data-src="https://img.example/a.jpg" alt="A"><p>Second.</p>')

    assert [(b.type, b.text or b.image_url) for b in blocks] == [
        ("heading", "Title"),
        ("paragraph", "First."),
        ("image", "https://img.example/a.jpg"),
        ("paragraph", "Second."),
    ]


def test_scripts_styles_and_forms_are_not_page_text() -> None:
    blocks, _ = read_blocks('<p>Visible.</p><script>var a = 1;</script><style>p{}</style><form><label>Name</label></form>')

    assert [b.text for b in blocks] == ["Visible."]


def test_line_breaks_and_spaces_are_tidied() -> None:
    blocks, _ = read_blocks("<p>One<br>two   three\n four</p>")

    assert blocks[0].text == "One two three four"


def test_an_image_without_a_web_address_is_skipped() -> None:
    blocks, _ = read_blocks('<img src="data:image/gif;base64,AAAA"><img src="/relative.jpg">')

    assert blocks == []


def test_links_keep_their_text_and_address() -> None:
    _, links = read_blocks('<p><a href="https://other.example">Other site</a> <a href="#top">Top</a></p>')

    assert [(link.text, link.href) for link in links] == [("Other site", "https://other.example")]


def test_emails_come_from_mailto_links_and_text() -> None:
    blocks, links = read_blocks('<p>Write to Me@Example.com or <a href="mailto:shop@example.com?subject=Hi">here</a>.</p>')

    assert find_emails(blocks, links) == ["shop@example.com", "me@example.com"]


def test_phone_numbers_as_people_write_them() -> None:
    blocks, _ = read_blocks("<p>Call 505-920-9307 or (505) 555 0134. Order no. 123456789012 is not one.</p>")

    assert find_phones(blocks) == ["505-920-9307", "(505) 555 0134"]
