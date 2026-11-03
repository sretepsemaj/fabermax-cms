"""Gallery & Jeweler: a gallery, jeweler or fine maker whose pieces are the point (Joyce Robins).

The home is two sections: the featured pieces drifting by in a loop, names
appearing when pointed at, then the collections as photo tiles. Dressed in
the Gallery & Jeweler family.
"""
from __future__ import annotations

from .starter import PageRecipe, RecipeSection, SiteStarter


def _s(template: str, variant: str, **options: str) -> RecipeSection:
    return RecipeSection(f"slot_section.{template}", variant, **options)  # type: ignore[arg-type]


GALLERY_JEWELER = SiteStarter(
    key="gallery_jeweler",
    label="Gallery & Jeweler",
    family_key="gallery_atelier",
    business_type="maker_studio",
    gallery_layout="drawer",
    pages=(
        PageRecipe("Home", "/", "home", (
            _s("piece_banner", "names_on_hover"),
            _s("collections", "tiles", heading_level="h1"),
        ), in_menu=False),
        PageRecipe("Work", "/work", "media"),
        PageRecipe("About", "/about", "content", (
            _s("feature_split", "photo_right", heading_level="h1"),
            _s("quote", "beside_photo"),
        )),
        PageRecipe("Contact", "/contact", "contact", (
            _s("contact_visit", "beside_photo", heading_level="h1"),
        )),
    ),
    style_guide=(
        "A gallery, not a shop window: the pieces carry the page. Photos large and shown whole on warm white, "
        "few words, generous space. Headings are short and quick to read, a few words each, in a fine serif; "
        "menus in small capitals. Words are warm and exact: what a piece is made of and who made it. "
        "Motion is gentle and alive: pieces drift by, names appear when pointed at, nothing flashes."
    ),
)
