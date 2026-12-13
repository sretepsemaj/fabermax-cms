from app.services.site_import.apply.visibility import missing_parts, page_missing_parts


def test_unknown_fields_are_prose_and_rich_text_is_compared_as_words():
    value = {"unrendered_paragraph": "<p>Earth &amp; sky.</p><p>The <em>blue</em> horizon.</p>",
             "layout": "slot_section.text", "id": "import_3", "schema": "page.sections.v1",
             "action": {"label": "Read more", "href": "https://source.example/transport"}}
    html = "<html><body><p> Earth &amp; sky. </p>\n<p>The blue horizon.</p><a>Read more</a></body></html>"
    assert missing_parts("/about", value, html) == []
    issues = missing_parts("/about", value, html.replace("blue", "red"))
    assert len(issues) == 1
    assert issues[0]["message"] == "Missing text: Earth & sky. The blue horizon."
    assert issues[0]["details"]["part"] == "content.unrendered_paragraph"


def test_head_script_and_link_urls_do_not_count_as_visible_words_or_images():
    value = {"title": "Lost title", "photo": {"source": "path", "path": "/media/lost.webp"}}
    html = ('<html><head><title>Lost title</title></head><body>'
            '<script>Lost title</script><a href="/media/lost.webp">Elsewhere</a></body></html>')
    issues = missing_parts("/about", value, html)
    assert [i["message"] for i in issues] == ["Missing text: Lost title", "Missing picture: /media/lost.webp."]


def test_unrecognized_image_and_contact_fields_keep_the_section_identity():
    content = {"sections": [{"id": "contact-section", "type": "slot_section", "layout": "slot_section.text",
                             "content": {"values": {"ignored_email": "owner@studio.example",
                                                    "ignored_picture": {"source": "path", "path": "/media/door.webp"}}}}]}
    issues = page_missing_parts("/contact", content, "<html><body>Nothing here</body></html>")
    assert len(issues) == 2
    assert all(i["location"] == "/contact" and i["details"]["sectionId"] == "contact-section"
               and i["details"]["sectionPosition"] == 1 for i in issues)
    assert "owner@studio.example" in issues[0]["message"]
    assert "/media/door.webp" in issues[1]["message"]


def test_slideshow_html_counts_later_frames_and_captions_but_not_other_attributes():
    html = ('<html><body><section data-slides=\'[{"src":"/media/later.webp","alt":"Later alt",'
            '"title":"Later title"}]\'></section><div data-unused="Missing words"></div></body></html>')
    assert missing_parts("/", {"photo": {"source": "path", "path": "/media/later.webp", "alt": "Later alt"},
                               "title": "Later title"}, html) == []
    assert missing_parts("/", {"ignored_paragraph": "Missing words"}, html)[0]["message"] == "Missing text: Missing words"
