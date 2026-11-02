from __future__ import annotations

import pytest

from app.cms.slot_layouts.css import scoped_css
from app.cms.slot_layouts.errors import LayoutError

SCOPE = '[data-slot-section="sec_1"]'


def test_every_selector_is_put_under_the_section() -> None:
    css = scoped_css(".copy, h2 { gap: var(--site-space-3) }", SCOPE)

    assert css == f"{SCOPE} .copy, {SCOPE} h2 {{ gap: var(--site-space-3) }}"


def test_scope_targets_the_section_itself() -> None:
    assert scoped_css(":scope { display: grid }", SCOPE) == f"{SCOPE} {{ display: grid }}"


def test_media_queries_keep_their_rules_scoped() -> None:
    css = scoped_css("@media (min-width: 40rem) { .copy { grid-template-columns: 1fr 1fr } }", SCOPE)

    assert css == f"@media (min-width: 40rem) {{ {SCOPE} .copy {{ grid-template-columns: 1fr 1fr }} }}"


@pytest.mark.parametrize(
    "css",
    [
        ".a { color: var(--site-color-text) }",
        ".a { margin: calc(var(--site-space-3) * 2) auto }",
        ".a { font-size: clamp(var(--site-text-body), 2vw, var(--site-text-h2)) }",
        ".a { background-color: color-mix(in srgb, var(--site-color-panel) 40%, transparent) }",
        ".a { border: 1px solid var(--site-color-border) }",
        ".a { background: var(--site-color-bg-soft) }",
        ".a { padding-inline: max(var(--site-space-3), calc((100% - var(--site-container-width)) / 2)) }",
        ".a:hover { transform: translateY(-2px); transition: transform 200ms }",
        ".a { grid-template-columns: repeat(3, minmax(0, 1fr)) }",
        ".a > p + p { margin-block-start: 0 }",
        ".a { mask-image: linear-gradient(90deg, transparent, var(--site-color-text) 14%, var(--site-color-text) 86%, transparent) }",
        ".a { clip-path: inset(50%) }",
        ".a { animation-direction: reverse }",
    ],
)
def test_theme_based_css_is_allowed(css: str) -> None:
    assert scoped_css(css, SCOPE)


@pytest.mark.parametrize(
    ("css", "message"),
    [
        (".a { color: #ff0000 }", "theme color"),
        (".a { color: red }", "theme color"),
        (".a { background-color: rgb(255, 0, 0) }", "rgb"),
        (".a { background: url(https://x/a.png) }", "background"),
        (".a { background: beige }", "theme color"),
        (".a { width: calc((10in) / 2) }", "unit"),
        (".a { background-image: url(x.png) }", "background-image"),
        (".a { font-family: Comic Sans }", "theme font"),
        (".a { content: 'hi' }", "content"),
        (".a { color: var(--evil) }", "theme variable"),
        (".a { width: 10in }", "unit"),
        (".a { position: fixed !important }", "!important"),
        ("@import url(x.css);", "@import"),
        ("@font-face { font-family: x }", "@font-face"),
        ("#hero { gap: 0 }", "not by id"),
        (".a { mask-image: url(x.png) }", "mask-image"),
        (".a { mask-image: linear-gradient(90deg, #000, transparent) }", "theme color"),
        (".a { background: linear-gradient(red, transparent) }", "theme color"),
    ],
)
def test_css_that_could_break_the_theme_or_reach_outside_is_refused(css: str, message: str) -> None:
    with pytest.raises(LayoutError, match=message):
        scoped_css(css, SCOPE)


def test_very_long_css_is_refused() -> None:
    with pytest.raises(LayoutError, match="at most"):
        scoped_css(".a { gap: 0 }" * 1000, SCOPE)


def test_a_selector_for_the_whole_page_only_reaches_inside_the_section() -> None:
    assert scoped_css("body, header { margin: 0 }", SCOPE) == f"{SCOPE} body, {SCOPE} header {{ margin: 0 }}"
