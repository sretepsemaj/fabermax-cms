"""The three screens every scene is designed for: a phone, a tablet and a laptop.

Defined once. Templates and shared styles never write a width; they name a
screen with the custom media syntax, `@media (--laptop) { ... }`, and the
name becomes its query here (for a section's CSS, slot_layouts/css.py) or in
the frontend's copy, frontend/src/styles/screens.mjs (for shared styles and
pages, at build time). tests/cms/test_screens.py keeps the two copies the
same and fails on a public template that writes a width of its own.

Two edges make the three screens: a tablet from 48rem (768px), a laptop
from 64rem (1024px).
"""
from __future__ import annotations

import re

SCREEN_QUERIES: dict[str, str] = {
    "phone": "(max-width: 47.99rem)",
    "tablet": "(min-width: 48rem) and (max-width: 63.99rem)",
    "tablet-up": "(min-width: 48rem)",
    "below-laptop": "(max-width: 63.99rem)",
    "laptop": "(min-width: 64rem)",
}

# The size each screen is pictured at (the scene sheet): width and height in CSS pixels.
SCREEN_SIZES: dict[str, tuple[int, int]] = {"phone": (390, 844), "tablet": (820, 1180), "laptop": (1280, 800)}

_NAMED = re.compile(r"\(--([a-z-]+)\)")


def expand_screens(query: str) -> str:
    """A media query with each named screen, (--laptop), replaced by its query."""
    def screen(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in SCREEN_QUERIES:
            raise ValueError(f"there is no screen called --{name}; use one of {', '.join(SCREEN_QUERIES)}")
        return SCREEN_QUERIES[name]
    return _NAMED.sub(screen, query)
