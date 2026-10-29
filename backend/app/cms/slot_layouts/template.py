"""What a built-in template is: a layout with slots, its CSS, its looks, and notes for the form."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Variant:
    """One look of a layout. Its CSS is in the layout's, under :scope[data-variant="<key>"]."""
    key: str
    label: str


@dataclass(frozen=True)
class BuiltinLayout:
    key: str
    label: str
    description: str
    source: str
    css: str
    # The looks people choose from; the first is the default.
    variants: tuple[Variant, ...]
    # What it is for, and which kinds of business it suits ("all", or site profile types).
    tags: tuple[str, ...] = ()
    business_types: tuple[str, ...] = ("all",)
    # Per slot ("title", or "cards.title" inside a list): what goes there, and an example,
    # shown in the form as help and as the empty field's sample text; never stored.
    hints: Mapping[str, str] = field(default_factory=dict)
    examples: Mapping[str, str] = field(default_factory=dict)

    @property
    def default_variant(self) -> str:
        return self.variants[0].key


# A tint of the theme's own text color over its background: visible in any theme, light or dark.
SOFT_TINT = "color-mix(in srgb, var(--site-color-text) 6%, var(--site-color-bg))"
# Every template's outer spacing and width, so sections line up down the page.
FRAME = "max-width: var(--site-container-width); margin-inline: auto; padding-inline: var(--site-space-page-gutter);"


def soft_band(variant: str = "soft_band") -> str:
    return f':scope[data-variant="{variant}"] {{ background-color: {SOFT_TINT}; }}'
