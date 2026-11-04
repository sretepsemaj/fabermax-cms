"""What a site starter is: pages made of templates in chosen looks, and a first style guide.

A recipe refers to templates by key and holds no copies, so improving a
template improves every starter that uses it.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class RecipeSection:
    layout: str
    variant: str
    heading_level: Literal["h1", "h2"] | None = None
    transition: Literal["none", "scene"] = "none"
    anchor: str | None = None
    nav_label: str | None = None
    # What a section that shows a collection shows: its pieces, or one photo per category.
    shows: Literal["pieces", "categories"] = "pieces"

    def settings(self) -> dict[str, str]:
        result = {"variant": self.variant}
        if self.heading_level:
            result["heading_level"] = self.heading_level
        if self.transition != "none":
            result["transition"] = self.transition
        if self.anchor:
            result["anchor"] = self.anchor
        if self.nav_label:
            result["nav_label"] = self.nav_label
        return result


@dataclass(frozen=True)
class PageRecipe:
    title: str
    path: str
    # A page template: home, content, contact, or media (a gallery, which has no sections).
    template: str
    sections: tuple[RecipeSection, ...] = ()
    in_menu: bool = True


@dataclass(frozen=True)
class SiteStarter:
    # Stable recipe key. Older starters also use it as their business type.
    key: str
    label: str
    pages: tuple[PageRecipe, ...]
    style_guide: str
    family_key: str | None = None
    business_type: str | None = None
    # How store (media) pages show their pieces: "grid", "drawer" (photos only,
    # the name and details slide out of the photo pointed at), or "flow" (each piece
    # fills the screen in turn as people scroll).
    gallery_layout: str = "grid"
    # How pieces sit in their frames on a site in this Style: "whole" (never
    # cropped, for art) or "filled" (cropped to fill, for jewelry and products).
    # None keeps the design family's choice.
    pictures: Literal["whole", "filled"] | None = None
    # The footer on a site in this Style: "page" closes the page in the page's own
    # colors, a calm last scene, instead of the design family's band; None keeps the
    # family's.
    footer_tone: Literal["page"] | None = None

    @property
    def site_profile_type(self) -> str:
        return self.business_type or self.key
