"""What a Style is (in code, a site starter), all in one file per Style:

- its pages, each made of scenes in chosen looks (app/cms/scenes.py);
- its look (StyleLook): the Skin it wears, its store pages, how pieces sit
  in their frames, how its pages close, and how much it moves;
- a first style guide for its words.

The header steps back for scroll-in scenes and a piece's photo grows into
its page in every Style; they are not choices. A recipe refers to templates
by key and holds no copies, so improving a template improves every Style
that uses it.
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
class StyleLook:
    """How a Style looks and moves beyond its pages, in one place.

    The Skin gives the colours, fonts, header and footer design; the rest is the
    Style's own and the same in every Skin it wears.
    """

    # The Skin (a design family's key): colours, fonts, header and footer design.
    skin: str
    # Store (media) pages: "grid", "drawer" (photos only; the name and details slide out
    # of the photo pointed at), or "flow" (each piece fills the screen in turn).
    store: Literal["grid", "drawer", "flow", "scenes"] = "grid"
    # How pieces sit in their frames: "whole" (never cropped, for art) or "filled"
    # (cropped to fill, for jewelry and products). None keeps the Skin's.
    pictures: Literal["whole", "filled"] | None = None
    # How pages close: "skin" (the Skin's footer band) or "page" (in the page's own
    # colours, a calm last scene).
    footer: Literal["skin", "page"] = "skin"
    # How much it moves (the motion choice). None keeps the Skin's.
    pace: Literal["none", "subtle", "lively"] | None = None


@dataclass(frozen=True)
class SiteStarter:
    """A Style: its pages, made of scenes in chosen looks (app/cms/scenes.py), its look,
    and a first style guide for the words. One file per Style."""

    # Stable recipe key. Older starters also use it as their business type.
    key: str
    label: str
    pages: tuple[PageRecipe, ...]
    style_guide: str
    business_type: str | None = None
    # Its look; None for a Style without a Skin of its own (it keeps the site's design).
    look: StyleLook | None = None

    @property
    def site_profile_type(self) -> str:
        return self.business_type or self.key

    # The look's parts by their older names, for the code that reads them.
    @property
    def family_key(self) -> str | None:
        return self.look.skin if self.look else None

    @property
    def gallery_layout(self) -> str:
        return self.look.store if self.look else "grid"

    @property
    def pictures(self) -> Literal["whole", "filled"] | None:
        return self.look.pictures if self.look else None

    @property
    def footer_tone(self) -> Literal["page"] | None:
        return "page" if self.look and self.look.footer == "page" else None

    @property
    def pace(self) -> Literal["none", "subtle", "lively"] | None:
        return self.look.pace if self.look else None
