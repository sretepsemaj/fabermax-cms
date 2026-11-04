"""Gallery basic: Gallery flow's calmer sister, for a simple site that still feels made.

The same Skin, the same pages and the same import as Gallery flow; only the
motion and the store change. The home opens on one large picture with the
name, then the work in a simple grid, a short story and a way to get in
touch, each section fading in picture first as it arrives (fm-picture, then
fm-after), with nothing pinned to the screen. Store pages are a clean grid of
whole pictures, each with its name and medium. About keeps its photo and
words side by side. Every screen, phone, tablet and laptop, has its own layout.
"""
from __future__ import annotations

from .starter import PageRecipe, RecipeSection, SiteStarter, StyleLook


def _s(template: str, variant: str, **options: str) -> RecipeSection:
    return RecipeSection(f"slot_section.{template}", variant, **options)  # type: ignore[arg-type]


GALLERY_BASIC = SiteStarter(
    key="gallery_basic",
    label="Gallery basic",
    look=StyleLook(skin="gallery_atelier", store="grid", pictures="whole", footer="page", pace="subtle"),
    business_type="maker_studio",
    pages=(
        PageRecipe("Home", "/", "home", (
            _s("hero", "beside", heading_level="h1"),
            _s("collection_showcase", "large_first"),
            _s("feature_split", "photo_left"),
            _s("call_to_action", "soft"),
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
        "A calm gallery: photos large and shown whole on warm white, one clear grid of the work, few words. "
        "Headings a few words each in a fine serif; menus in small capitals. Words are warm and exact: what a "
        "piece is made of and who made it. Motion is gentle: each section's picture arrives, then its words."
    ),
)
