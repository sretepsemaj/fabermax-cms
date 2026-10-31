from __future__ import annotations

from app.services.site_config._defaults import default_site_config
from app.services.site_config.palette import (
    palette_from_site_colors,
    site_colors_from_palette,
    worked_out_colors,
)
from app.services.site_config.palette.contrast import contrast

PALETTE = {
    "background": "#fafaf7",
    "surface": "#f1f0ea",
    "text": "#16181d",
    "soft_text": "#5b6170",
    "brand": "#1e40af",
    "accent": "#f5c542",
    "dark": "#16181d",
}


def test_palette_from_site_colors_reads_the_seven_from_the_current_colors() -> None:
    colors = default_site_config()["theme"]["colors"]

    palette = palette_from_site_colors(colors)

    assert palette["background"] == colors["page"]["bg"]
    assert palette["surface"] == colors["page"]["panel"]
    assert palette["soft_text"] == colors["page"]["text_muted"]
    assert palette["brand"] == palette["accent"] == colors["button"]["bg"]
    assert palette["dark"] == colors["footer"]["bg"]
    assert palette["source"] == "site_colors"


def test_words_on_each_color_read_well() -> None:
    worked_out = worked_out_colors(PALETTE)

    assert worked_out is not None
    for color, words in (("brand", "on_brand"), ("accent", "on_accent"), ("dark", "on_dark")):
        assert contrast(PALETTE[color], worked_out[words]) >= 4.5, color


def test_words_on_a_pale_accent_are_dark() -> None:
    worked_out = worked_out_colors(PALETTE)

    assert worked_out is not None
    assert worked_out["on_accent"] == PALETTE["text"]


def test_hover_of_a_nearly_black_color_is_lighter() -> None:
    worked_out = worked_out_colors({**PALETTE, "brand": "#000000"})

    assert worked_out is not None
    assert worked_out["brand_hover"] != "#000000"


def test_worked_out_colors_need_seven_hex_codes() -> None:
    assert worked_out_colors({**PALETTE, "dark": "rgb(0 0 0)"}) is None


def test_a_palette_gives_the_page_and_button_colors() -> None:
    colors = site_colors_from_palette(PALETTE)

    assert colors["page"]["bg"] == PALETTE["background"]
    assert colors["page"]["text_muted"] == PALETTE["soft_text"]
    assert colors["button"]["bg"] == PALETTE["brand"]
    assert contrast(colors["button"]["bg"], colors["button"]["text"]) >= 4.5
