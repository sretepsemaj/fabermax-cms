"""Gallery flow: the Gallery & Jeweler look where the whole store fades, home to piece.

The home fades through the store's categories, one photo each, then through
its pieces; each category page fades piece to piece (the Flow gallery
layout); a tapped piece grows into its own page. Words only when asked for:
a name and the medium appear when a photo is pointed at or tapped once. About
is told in three or four scenes, picture first, so the whole site moves one way.
The Style imports use unless told otherwise (DEFAULT_STARTER). Dressed in the
Gallery & Jeweler family; another family is the same Style in another Skin.
"""
from __future__ import annotations

from .starter import PageRecipe, RecipeSection, SiteStarter, StyleLook


def _s(template: str, variant: str, **options: str) -> RecipeSection:
    return RecipeSection(f"slot_section.{template}", variant, **options)  # type: ignore[arg-type]


GALLERY_FLOW = SiteStarter(
    key="gallery_flow",
    label="Gallery flow",
    look=StyleLook(skin="gallery_atelier", store="flow", pictures="whole", footer="page", pace="lively"),
    business_type="maker_studio",
    pages=(
        PageRecipe("Home", "/", "home", (
            _s("scroll_collection", "whole", heading_level="h1", shows="categories"),
            _s("scroll_collection", "whole"),
        ), in_menu=False),
        PageRecipe("Work", "/work", "media"),
        PageRecipe("About", "/about", "content", (
            _s("picture_scenes", "alternating", heading_level="h1"),
        )),
        PageRecipe("Contact", "/contact", "contact", (
            _s("contact_visit", "beside_photo", heading_level="h1"),
        )),
    ),
    style_guide=(
        "A gallery people float through: the photos do the talking. Photos large and shown whole on warm white, "
        "one at a time, fading into the next; words only when asked for, a name on the piece pointed at. "
        "Headings are short, a few words each, in a fine serif; menus in small capitals. Words are warm and exact: "
        "what a piece is made of and who made it. Motion is slow and continuous, never flashing."
    ),
)
