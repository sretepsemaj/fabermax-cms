"""Picture first: the skin of skins/picture-first/ as a Style. The picture always
arrives before its words, and the words always leave before the picture.

Home is one screen that never scrolls: the name on top, one painting at a time
changing every 8 seconds, the pages along the bottom. The store's pages give each
piece a scene of its own, its category, name and medium beside it (under it on a
phone). About is told in three or four scenes, image and words swapping sides on a
sideways screen. Each screen, phone, tablet and laptop, upright or sideways, has its
own layout.
"""
from __future__ import annotations

from .starter import PageRecipe, RecipeSection, SiteStarter, StyleLook


def _s(template: str, variant: str, **options: str) -> RecipeSection:
    return RecipeSection(f"slot_section.{template}", variant, **options)  # type: ignore[arg-type]


PICTURE_FIRST = SiteStarter(
    key="picture_first",
    label="Picture first",
    look=StyleLook(skin="picture_first", store="scenes", pictures="whole", footer="page", pace="subtle"),
    business_type="maker_studio",
    pages=(
        PageRecipe("Home", "/", "home", (
            _s("home_stage", "clock", heading_level="h1"),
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
        "Picture first: the painting arrives, then its words; the words leave, then the painting. "
        "Few words: a name, a category, the medium. Headings a few words each in a fine serif; menus in small "
        "capitals. About is three or four short parts, each with its own image and 40 words or fewer. "
        "Motion is calm, one thing at a time."
    ),
)
