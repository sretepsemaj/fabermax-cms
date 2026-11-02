import json

from app.cms.starters import STARTERS
from app.services.site_demos.blueprint import blueprint_snapshot


def test_neutral_preview_uses_the_saved_recipe() -> None:
    page = blueprint_snapshot()["pages"]["items"][0]
    assert [section["layout"] for section in page["content"]["sections"]] == [part.layout for part in STARTERS["blueprint_one_page"].pages[0].sections]
    assert page["published"] and not page["show_in_nav"]  # Static review only; its section links supply the menu.


def test_neutral_preview_contains_no_customer_content() -> None:
    encoded = json.dumps(blueprint_snapshot()).lower()
    for forbidden in ("rocky mountain", "rockymountainrfg", "new mexico", "roofline studio", "/source-media/"):
        assert forbidden not in encoded


def test_preview_values_are_not_shared_between_sites() -> None:
    first = blueprint_snapshot()
    first["pages"]["items"][0]["content"]["sections"][0]["content"]["values"]["title"] = "An owner's edit"
    assert blueprint_snapshot()["pages"]["items"][0]["content"]["sections"][0]["content"]["values"]["title"] != "An owner's edit"
