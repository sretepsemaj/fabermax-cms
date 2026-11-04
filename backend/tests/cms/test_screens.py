"""The three screens are defined once: the frontend's copy matches, and no public
template or shared style writes a width of its own."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from app.cms.screens import SCREEN_QUERIES, expand_screens
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS

FRONTEND = Path(__file__).resolve().parents[3] / "frontend" / "src"
# Where public pages get their look: shared styles and the public parts of features.
PUBLIC_STYLES = [
    *sorted((FRONTEND / "styles").rglob("*.css")),
    *sorted(path for path in FRONTEND.joinpath("features").rglob("*") if "public" in path.parts and path.suffix in {".css", ".astro"}),
    *sorted((FRONTEND / "components" / "public").rglob("*.astro")),
]
_WIDTH_QUERY = re.compile(r"@media[^{]*\((?:min|max)-width\s*:")


def test_the_frontends_screens_match_the_backends() -> None:
    text = (FRONTEND / "styles" / "screens.mjs").read_text()
    frontend = dict(re.findall(r"'([a-z-]+)': '([^']+)'", text))

    assert frontend == SCREEN_QUERIES


def test_a_named_screen_becomes_its_query() -> None:
    assert expand_screens("(--laptop) and (hover: hover)") == "(min-width: 64rem) and (hover: hover)"


def test_an_unknown_screen_is_refused() -> None:
    with pytest.raises(ValueError, match="no screen called --watch"):
        expand_screens("(--watch)")


@pytest.mark.parametrize("key", sorted(BUILTIN_LAYOUTS))
def test_a_template_names_its_screens(key: str) -> None:
    assert not _WIDTH_QUERY.search(BUILTIN_LAYOUTS[key].css)


def test_public_styles_name_their_screens() -> None:
    own = [str(path.relative_to(FRONTEND)) for path in PUBLIC_STYLES if _WIDTH_QUERY.search(path.read_text())]

    assert own == []
