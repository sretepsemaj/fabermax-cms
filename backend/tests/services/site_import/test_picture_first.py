"""Source fidelity regressions independent of the Classic reader's result."""
from __future__ import annotations

import json

from app.services.redirects.import_identity import destinations, rewrite_links
from app.services.site_import.apply.picture_first import build_picture_first_spec
from app.services.site_import.apply.prepared import prepare_import
from app.services.site_import.squarespace.fidelity_html import (
    main_navigation,
    read_fidelity_html,
)
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import BASE, FixtureFetcher
from tests.support.helpers.site_import_picture_first import (
    NAV,
    PictureFirstFetcher,
    picture_first_source,
    unsupported_description,
)


def read(bodies):
    return read_squarespace_site(BASE, PictureFirstFetcher(overrides=bodies), picture_first=True)


def test_import_omits_picture_split_even_after_template_validation(db):
    bodies, _, _ = picture_first_source()
    spec = build_picture_first_spec(read(bodies))
    stories = [p for p in spec.pages if p.template in {"content", "contact"}]
    assert stories
    # Preparation resolves the mapper's media references before validating page content.
    prepared = prepare_import(db, spec, PictureFirstFetcher(overrides=bodies), fresh=True, replace=False)
    assert not prepared.issues
    for contents in ([p.content for p in stories], [prepared.pages[p.path]["content"] for p in stories]):
        assert any(s["layout"] == "slot_section.feature_split" for content in contents for s in content["sections"])
        for content in contents:
            assert "picture_split" not in content
            for section in content["sections"]:
                assert {"picture_size", "picture_side", "words_size", "words_align", "words_color"}.isdisjoint(section.get("settings", {}))


def test_only_identical_home_slideshow_is_merged():
    bodies, _, _ = picture_first_source()
    original = read(bodies)
    assert original.aliases["/slideshow"] == "/"
    assert all(destination == "/" for destination in original.aliases.values())
    bodies["/slideshow?format=json"] = bodies["/slideshow?format=json"].replace("Home view 1", "A different view")
    # An arbitrary identical page, including an empty one, must not be deduplicated.
    bodies["/sitemap.xml"] = bodies["/sitemap.xml"].replace("</urlset>", f"<url><loc>{BASE}/empty-copy</loc></url></urlset>")
    bodies["/empty-copy?format=json"] = bodies["/empty?format=json"]
    plan = read(bodies)
    assert plan.aliases == {}
    paths = {p.path for p in plan.pages}
    assert {"/", "/slideshow", "/empty", "/empty-copy"} <= paths
    spec = build_picture_first_spec(plan)
    assert any(p.path == "/portfolios/slideshow" for p in spec.pages)
    assert [p.content["sections"] for p in spec.pages if p.path in {"/empty", "/empty-copy"}] == [[], []]


def test_identical_home_alias_with_unsupported_blocks_merges_and_keeps_reports():
    bodies, _, _ = picture_first_source()
    for path in ("/", "/slideshow"):
        data = json.loads(bodies[path + "?format=json"])
        data["mainContent"] = '<video id="home-video"></video>'
        bodies[path + "?format=json"] = json.dumps(data)
    plan = read(bodies)
    assert plan.aliases["/slideshow"] == "/"
    assert "/slideshow" not in {p.path for p in plan.pages}
    spec = build_picture_first_spec(plan)
    assert [r for r in spec.not_moved if r["part"] == "home-video"] == [
        {"page": path, "reason": "not moved: video", "part": "home-video"}
        for path in ("/", "/slideshow")]
    # Different unsupported content must still prevent the merge.
    data["mainContent"] = '<form id="home-video"></form>'
    bodies["/slideshow?format=json"] = json.dumps(data)
    assert "/slideshow" in {p.path for p in read(bodies).pages}


def test_gallery_description_omissions_keep_item_identity_and_words():
    bodies, _, _ = picture_first_source()
    data = json.loads(bodies["/landscapes-series?format=json"])
    for item in data["items"]:
        item["body"] = unsupported_description()
    bodies["/landscapes-series?format=json"] = json.dumps(data)
    spec = build_picture_first_spec(read(bodies))
    records = [r for r in spec.not_moved if r["page"] == "/landscapes-series"]
    assert [(r["item"], r["reason"], r["part"]) for r in records] == [
        (item["fullUrl"], f"not moved: {kind}", f"item-{part}")
        for item in data["items"] for kind, part in [("video", "video"), ("iframe", "frame"), ("form", "form")]]
    for media in (m for m in spec.media if m.category == "landscapes-series"):
        assert media.description == (
            "Before the video.\n\nVideo caption.\n\nBetween video and frame.\n\nBefore the form.\n\nAfter the form.")


def test_hub_is_identified_from_linked_images_not_title_or_fixed_address():
    bodies, _, _ = picture_first_source()
    bodies = {path.replace("/portfolios", "/work-archive"): body.replace("/portfolios", "/work-archive").replace("Portfolios", "Our work")
              for path, body in bodies.items()}
    spec = build_picture_first_spec(read(bodies))
    hub = next(p for p in spec.pages if p.path == "/work-archive")
    assert hub.title == "Our work" and hub.template == "media"
    gallery = next(p for p in spec.pages if p.path == "/work-archive/landscapes-series")
    assert gallery.parent_path == "/work-archive" and not gallery.show_in_nav
    assert [p.path for p in sorted((p for p in spec.pages if p.parent_path), key=lambda p: p.nav_order)] == [
        "/work-archive/desert-greens", "/work-archive/landscapes-series", "/work-archive/white-sands"]
    assert next(p for p in spec.pages if p.path == "/page-3").title == "Mary Silverwood continued"
    home = next(p for p in spec.pages if p.path == "/")
    action = home.content["sections"][1]["content"]["values"]["action"]
    assert (action["href"], action["label"]) == ("/work-archive", "Our work")


def test_reader_keeps_item_identity_and_metadata_without_changing_classic():
    bodies, _, _ = picture_first_source()
    data = json.loads(bodies["/landscapes-series?format=json"])
    data["items"][0].update(price="$250", size="12 x 16", materials=["pastel", "paper"], altText="Mesa at sunset")
    bodies["/landscapes-series?format=json"] = json.dumps(data)
    plan = read(bodies)
    spec = build_picture_first_spec(plan)
    mesa = next(m for m in spec.media if m.title == "Blue Mesa")
    assert (mesa.price, mesa.size, mesa.materials, mesa.alt_text) == ("$250", "12 x 16", ["pastel", "paper"], "Mesa at sunset")
    assert spec.item_destinations["/landscapes-series/old-mesa"] == mesa.key
    block = next(p for p in plan.pages if p.path == "/landscapes-series").blocks[0]
    assert block.source_id == "mesa" and block.source_data == data["items"][0]
    classic = read_squarespace_site(BASE, PictureFirstFetcher(overrides=bodies))
    assert classic.navigation == [] and classic.aliases == {}
    classic_block = next(p for p in classic.pages if p.path == "/landscapes-series").blocks[0]
    assert classic_block.source_data == {} and classic_block.html == ""
    # Also retain the original fixture's Classic duplicate-page behavior.
    classic = read_squarespace_site(BASE, FixtureFetcher())
    assert "/home-copy" not in {p.path for p in classic.pages}


def test_main_navigation_ignores_footer_content_and_responsive_duplicates():
    bodies, _, _ = picture_first_source()
    assert [(link.href, link.text) for link in main_navigation(bodies["/"])] == NAV
    assert [(link.href, link.text) for link in read(bodies).navigation] == NAV


def test_unsupported_blocks_report_once_and_keep_adjacent_and_contained_words():
    reader = read_fidelity_html('<p>Before.</p><div class="sqs-block sqs-block-video" id="video-one">'
                                '<p>Video caption.</p><iframe src="https://video.example"></iframe></div>'
                                '<p>Between.</p><form><button>Do not copy form controls</button></form><p>After.</p>', BASE)
    assert [b.text for b in reader.blocks] == ["Before.", "Video caption.", "Between.", "After."]
    assert reader.omissions == [{"reason": "not moved: video", "part": "video-one"},
                                {"reason": "not moved: form", "part": "form-2"}]


def test_four_pictures_keep_words_from_each_later_picture_as_text():
    bodies, _, _ = picture_first_source()
    spec = build_picture_first_spec(read(bodies))
    page = next(p for p in spec.pages if p.path == "/many-pictures")
    sections = page.content["sections"]
    assert sum(s["layout"] == "slot_section.feature_split" for s in sections) == 4
    for index in (5, 6):
        text = next(s for s in sections if s["content"]["values"].get("title") == f"Picture heading {index}")
        assert text["layout"] == "slot_section.text"
        assert f"Picture words {index}." in text["content"]["values"]["body"]
    omitted = [r for r in spec.not_moved if r["reason"] == "not moved: more than four pictures on a page"]
    assert len(omitted) == 2 and omitted[0]["part"] != omitted[1]["part"]
    assert all(r["page"] == "/many-pictures" for r in omitted)


def test_exact_source_links_use_stored_slug_not_title_and_keep_query_and_fragment():
    bodies, _, _ = picture_first_source()
    spec = build_picture_first_spec(read(bodies))
    key = spec.item_destinations["/landscapes-series/old-mesa"]
    target = destinations(spec, {key: {"slug": "the-actual-unique-stored-slug"}}, {})
    link = BASE + "/landscapes-series/old-mesa?view=large#detail"
    external = "https://elsewhere.example/landscapes-series/old-mesa"
    content = {"action": {"href": link, "label": "Same words"},
               "body": f'<a href="{link}">Mesa</a><a href="{external}">Outside</a>'}
    rewritten = rewrite_links(content, BASE, target)
    destination = "/portfolios/landscapes-series/the-actual-unique-stored-slug?view=large#detail"
    assert rewritten["action"] == {"href": destination, "label": "Same words"}
    assert rewritten["body"] == f'<a href="{destination}">Mesa</a><a href="{external}">Outside</a>'


def test_contact_override_wins_over_discovered_email():
    bodies, _, _ = picture_first_source(found_email=True)
    spec = build_picture_first_spec(read(bodies), contact_email="override@example.test")
    contact = next(p for p in spec.pages if p.path == "/contact")
    assert contact.content["sections"][-1]["content"]["values"]["email"]["href"] == "mailto:override@example.test"


def test_inline_documents_keep_surrounding_words_in_order():
    bodies, _, _ = picture_first_source()
    data = json.loads(bodies["/selected-press?format=json"])
    data["mainContent"] = '<p>Read <a href="/s/first.pdf">First publication</a> then <a href="/s/second.pdf">Second publication</a> today.</p>'
    bodies["/selected-press?format=json"] = json.dumps(data)
    spec = build_picture_first_spec(read(bodies))
    press = next(p for p in spec.pages if p.path == "/selected-press")
    sections = press.content["sections"]
    assert [s["layout"] for s in sections] == ["slot_section.text", "slot_section.link_list", "slot_section.text",
                                              "slot_section.link_list", "slot_section.text"]
    assert [s["content"]["values"].get("body") for s in sections[::2]] == ["Read", "then", "today."]
    assert [s["content"]["values"]["links"][0]["link"]["label"] for s in sections[1::2]] == ["First publication", "Second publication"]


def test_nested_empty_page_is_not_mistaken_for_a_gallery_item():
    bodies, _, _ = picture_first_source()
    bodies["/sitemap.xml"] = bodies["/sitemap.xml"].replace("</urlset>", f"<url><loc>{BASE}/story/continued</loc></url></urlset>")
    bodies["/story/continued?format=json"] = bodies["/empty?format=json"]
    spec = build_picture_first_spec(read(bodies))
    page = next(p for p in spec.pages if p.path == "/story/continued")
    assert page.template == "content" and page.content["sections"] == []
