from app.cms.design_families import DESIGN_FAMILIES
from app.services.site_config.palette import palette_problems
from app.services.site_config.palette.contrast import contrast
from app.services.site_import.colors.palette import (
    palette_from_old_site,
    readable,
    theme_colors,
)

FAMILY = DESIGN_FAMILIES["gallery_atelier"]


def test_an_old_sites_colors_become_the_seven() -> None:
    palette = palette_from_old_site(
        {"background": "#ffffff", "text": "#444444", "button": "#272727", "link_hover": "#73c3d3"}, FAMILY,
    )

    assert palette is not None
    assert (palette["background"], palette["text"], palette["brand"], palette["accent"]) == ("#ffffff", "#444444", "#272727", "#73c3d3")
    assert palette["source"] == "old_site"
    assert palette_problems(palette) == []


def test_words_too_pale_to_read_take_the_headings_color() -> None:
    palette = palette_from_old_site({"background": "#ffffff", "text": "#a3a3a3", "heading": "#333333"}, FAMILY)

    assert palette is not None and palette["text"] == "#333333"


def test_words_that_never_read_are_darkened_until_they_do() -> None:
    assert contrast(readable("#c8c8c8", "#ffffff"), "#ffffff") >= 4.5


def test_a_button_that_barely_shows_on_the_page_is_not_the_brand() -> None:
    palette = palette_from_old_site({"background": "#ece9e2", "button": "#dedede", "link": "#9e320b"}, FAMILY)

    assert palette is not None and palette["brand"] == "#9e320b"


def test_what_the_old_site_does_not_show_comes_from_the_family() -> None:
    palette = palette_from_old_site({"button": "#bc0523"}, FAMILY)

    assert palette is not None
    assert (palette["background"], palette["brand"]) == ("#fbf9f5", "#bc0523")


def test_an_old_site_with_no_colors_of_its_own_keeps_the_familys() -> None:
    assert palette_from_old_site({}, FAMILY) is None


def test_a_dark_footer_in_the_family_wears_the_palettes_dark() -> None:
    palette = palette_from_old_site({"background": "#ffffff", "text": "#222222", "footer": "#1a2e28"}, FAMILY)
    assert palette is not None

    colors = theme_colors(palette, FAMILY)

    assert colors["footer"]["bg"] == "#1a2e28"
    assert colors["header"]["bg"] == "#ffffff"
