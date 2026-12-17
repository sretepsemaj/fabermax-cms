"""Focused offline readings of visible header branding and role lettering."""
import json
from importlib.resources import files

import pytest

from app.services.site_config.fonts import CATALOGUE
from app.services.site_import.look_read import font_choice, read_roles

BASE = "https://studio.example"


@pytest.mark.parametrize("box", ['header', 'div id="header"', 'div class="masthead"'])
def test_only_innermost_visible_header_name_and_its_mark(box):
    product = '<div class="sqs-block-image logo"><img src="/piece.png"></div>'
    home = (f'<body class="site-title"><div class="site-title-wrapper">{product}<{box}>'
            '<div class="site-title">Outside lettering <h1 id="logo"><a href="/">A<span>rT</span> &amp; CO</a></h1>'
            '<img class="logo" src="/ink.png" alt="Ink"><nav><a>Menu</a></nav></div>'
            f'</{box.split()[0]}><main>{product}</main></div></body>')
    raw = read_roles(home, '#logo a { text-transform:lowercase }', BASE)
    assert raw["title"] == "art & co" and "lowercase" in raw["title_reason"]
    assert raw["logo"] == {"url": BASE + "/ink.png", "alt": "Ink"}


def test_page_wide_and_detached_branding_not_a_header():
    raw = read_roles('<body class="site-title"><div class="site-title-wrapper"><nav>Menu</nav><main>'
                     '<h1 class="logo">A work title<img src="/work.jpg"></h1></main></div></body>', '', BASE)
    assert raw["title"] is raw["logo"] is None


def test_variables_cascade_and_inheritance_follow_actual_words():
    raw = read_roles('<html><body><div id="header"><h1 class="logo"><a>Name</a></h1><nav><a>Shop</a></nav></div>'
                     '<main><h3 data-role="caption">Gallery</h3><p>Intro</p></main></body></html>',
                     ':root{--family:Georgia} body{font-family:var(--family)}#header{--family:Jost}'
                     '.logo a{font-family:var(--family)}.absent{--family:Ubuntu}body [data-role="caption"]{font-family:var(--none,Futura)}'
                     'h3{font-family:Ubuntu}#header > nav a{font-family:Verdana}.unused-nav{font-family:Arial}', BASE)
    assert {k: v["found"] for k, v in raw["fonts"].items()} == {
        "primary": "Georgia", "heading": "Futura", "brand": "Jost", "nav": "Verdana"}
    missing = read_roles('<html><body><header><h1 class="logo">A</h1><nav>Shop</nav></header><h3>Work</h3></body></html>',
                         ':root{--navigation-font-font-family:Ubuntu}@font-face{font-family:Ubuntu}', BASE)
    assert all(f["found"] is None and "unused" in f["reason"] for f in missing["fonts"].values())


def test_named_lookalikes_target_catalogue_keys_and_explain_substitution():
    table = json.loads(files("app.services.site_import").joinpath("font_lookalikes.json").read_text())
    catalogue_keys = {f["key"] for f in CATALOGUE}
    assert len(table) >= 3
    for source, key in table.items():
        assert key in catalogue_keys
        choice, reason = font_choice(source.lower().replace(" ", "-") + ", Arial, sans-serif")
        assert choice == key and f"free lookalike of {source}" in reason
    assert font_choice('Ubuntu')[0] == "ubuntu" and "Catalogue match" in font_choice('Ubuntu')[1]
    assert font_choice('Unlisted Example, serif')[0] == "georgia" and "category" in font_choice('Unlisted Example, serif')[1]
