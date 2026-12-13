from __future__ import annotations

import pytest

from app.models import CmsPage
from app.services.site_import.apply.seo import cut, prepare_seo, prose, unique_title
from app.services.site_import.apply.specs import ApplySpec, PageSpec
from app.services.site_import.seo_words import source_words


@pytest.mark.parametrize("value", ["https://example.org/contact", "/contact", "example.org", "press release.pdf", "picture notes.png", "Single"])
def test_addresses_files_and_placeholders_are_not_source_prose(value):
    assert prose(value) == ""
    assert source_words(value, "<b>Meaningful old words</b>") == "Meaningful old words"


def page(title, path, **kwargs):
    return PageSpec(title, path, "content", None, None, {}, **kwargs)


def test_factual_fallbacks_source_words_limits_and_parent_number_reservations():
    long = "The quiet violet mountains beyond the road beneath the evening sky " * 4
    spec = ApplySpec(source_site_title="<b>Old Studio</b>", source_site_description="Old pictures and stories.", pages=[
        page("Home", "/"), page("About", "/about", source_seo_title=" <b>Our old story</b> ", source_seo_description=long),
        page("Contact", "/contact", source_seo_title="https://example.org/contact", source_prose="Visit   the studio first. More words."),
        page("Empty", "/empty"), page("Parent words", "/parent"),
        page("One", "/parent/one", source_seo_title=long, parent_path="/parent"),
        page("Two", "/parent/two", source_seo_title=long, parent_path="/parent"),
        page("Three", "/parent/three", source_seo_title=long, parent_path="/parent"),
    ])
    spec.pages += [PageSpec("Views", "/views", "media", None, None, {}, picture_count=2),
                   PageSpec("Empty gallery", "/empty-gallery", "media", None, None, {})]
    sentinel = CmsPage(seo_title=cut(long, 60))
    values, defaults, summary = prepare_seo(spec, "Destination Studio", {"/sentinel": sentinel})
    assert defaults == {"title": "Old Studio", "description": "Old pictures and stories."}
    assert values["/"]["seo_title"] == "Destination Studio | Old pictures and stories."
    assert values["/about"] == {"seo_title": "Our old story", "seo_description": cut(long, 160)}
    assert values["/contact"]["seo_description"] == "Visit the studio first. More words."
    assert values["/empty"]["seo_description"] == "Empty, Destination Studio."
    assert values["/views"]["seo_description"] == "Views: 2 pictures by Destination Studio."
    assert values["/empty-gallery"]["seo_description"] == "Empty gallery: pictures by Destination Studio."
    assert values["/parent/one"]["seo_title"].endswith(" | Parent words")
    assert values["/parent/two"]["seo_title"].endswith(" | Parent words | 2")
    assert values["/parent/three"]["seo_title"].endswith(" | Parent words | 3")
    titles = [v["seo_title"] for v in values.values()] + [sentinel.seo_title]
    assert len(set(titles)) == len(titles)
    assert all(0 < len(v["seo_title"]) <= 60 and 0 < len(v["seo_description"]) <= 160 for v in values.values())
    assert "retained 4 titles and 1 descriptions" in summary
    assert unique_title("Words " * 20, "Parent " * 30, {cut("Words " * 20, 60)}).endswith("Parent")
    assert cut("word, next", 5) == "word"
