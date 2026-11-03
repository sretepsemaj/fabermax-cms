import pytest

from app.services.site_import.colors.css import (
    is_colorful,
    parse_color,
    top_level_rules,
)


@pytest.mark.parametrize(("value", "expected"), [
    ("#FFF", "#ffffff"),
    ("#1f4e5f", "#1f4e5f"),
    ("rgb(31, 78, 95)", "#1f4e5f"),
    ("rgb(31 78 95)", "#1f4e5f"),
    ("hsl(0, 0%, 100%)", "#ffffff"),
    ("white", "#ffffff"),
    ("#fff url(paper.png) repeat", "#ffffff"),
])
def test_parse_color_reads_each_way_css_writes_a_color(value: str, expected: str) -> None:
    assert parse_color(value) == expected


def test_parse_color_lays_a_see_through_color_over_the_page() -> None:
    assert parse_color("rgba(0, 0, 0, .5)", over="#ffffff") == "#808080"


@pytest.mark.parametrize("value", ["transparent", "rgba(0,0,0,0)", "none", "inherit", ""])
def test_parse_color_has_no_color_for_see_through_or_none(value: str) -> None:
    assert parse_color(value) is None


def test_top_level_rules_skip_media_queries() -> None:
    rules = top_level_rules("body{color:#111}@media (max-width:600px){body{color:#222}}a{color:#333 !important}")

    assert rules == [(["body"], {"color": "#111"}), (["a"], {"color": "#333"})]


def test_top_level_rules_skip_comments_and_imports() -> None:
    rules = top_level_rules('@import url("x.css");/* body{color:#000} */ H1 ,  .Title {COLOR: red}')

    assert rules == [(["h1", ".title"], {"color": "red"})]


@pytest.mark.parametrize(("color", "colorful"), [("#73c3d3", True), ("#b5572e", True), ("#272727", False), ("#949494", False), ("#fdfcfa", False)])
def test_is_colorful_tells_a_hue_from_a_gray(color: str, colorful: bool) -> None:
    assert is_colorful(color) is colorful
