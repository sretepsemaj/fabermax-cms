"""The three screens every scene is designed for: a phone, a tablet and a laptop.

Defined once. Templates and shared styles never write a width; they name a
screen with the custom media syntax, `@media (--laptop) { ... }`, and the
name becomes its query here (for a section's CSS, slot_layouts/css.py) or in
the frontend's copy, frontend/src/styles/screens.mjs (for shared styles and
pages, at build time). tests/cms/test_screens.py keeps the two copies the
same and fails on a public template that writes a width of its own.

The rules are the Picture first skin's (skins/picture-first/README.md): a
layout follows the screen's width and its shape, so a tablet turned sideways
gets the side-by-side layout. A phone is the default; a tablet is upright from
600px; sideways is wider than 5:4 from 640px (a tablet or a phone turned, a
small laptop); a laptop is sideways from 1100px.
"""
from __future__ import annotations

import re

SCREEN_QUERIES: dict[str, str] = {
    "phone": "(max-width: 599.98px), (max-width: 639.98px) and (min-aspect-ratio: 5/4)",
    "tablet": "(min-width: 600px) and (max-aspect-ratio: 5/4)",
    "tablet-up": "(min-width: 640px), (min-width: 600px) and (max-aspect-ratio: 5/4)",
    "sideways": "(min-aspect-ratio: 5/4) and (min-width: 640px)",
    "laptop": "(min-aspect-ratio: 5/4) and (min-width: 1100px)",
}

# The size each screen is pictured at (the scene sheet), width and height in CSS
# pixels: each upright and turned, and a laptop.
SCREEN_SIZES: dict[str, tuple[int, int]] = {
    "phone": (390, 844), "phone sideways": (844, 390),
    "tablet": (820, 1180), "tablet sideways": (1180, 820),
    "laptop": (1440, 900),
}

_NAMED = re.compile(r"\(--([a-z-]+)\)")


def expand_screens(query: str) -> str:
    """A media query with each named screen, (--laptop), replaced by its query.

    A screen that is a list of queries (phone, tablet-up) stands alone: in
    "(--phone) and (hover: hover)" the "and" would reach only its last part.
    """
    def screen(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in SCREEN_QUERIES:
            raise ValueError(f"there is no screen called --{name}; use one of {', '.join(SCREEN_QUERIES)}")
        expanded = SCREEN_QUERIES[name]
        if "," in expanded and query.strip() != match.group(0):
            raise ValueError(f"--{name} is a list of queries and stands alone in its @media")
        return expanded
    return _NAMED.sub(screen, query)
