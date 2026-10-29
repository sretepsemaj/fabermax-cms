"""The maker studio: people who make their own work and show or sell it (Joyce, Wendy)."""
from __future__ import annotations

from .starter import PageRecipe, RecipeSection, SiteStarter


def _s(template: str, variant: str) -> RecipeSection:
    return RecipeSection(f"slot_section.{template}", variant)


MAKER_STUDIO = SiteStarter(
    key="maker_studio",
    label="Maker Studio",
    pages=(
        PageRecipe("Home", "/", "home", (
            _s("hero", "beside"),
            _s("collection_showcase", "large_first"),
            _s("feature_split", "photo_left"),
            _s("collections", "cards"),
            _s("call_to_action", "soft"),
        ), in_menu=False),
        PageRecipe("Work", "/work", "media"),
        PageRecipe("About", "/about", "content", (
            _s("feature_split", "photo_right"),
            _s("quote", "beside_photo"),
            _s("process", "row"),
            _s("testimonials", "cards"),
        )),
        PageRecipe("Process", "/process", "content", (
            _s("process", "alternating"),
            _s("gallery_strip", "row"),
            _s("text", "title_beside"),
        )),
        PageRecipe("Commissions", "/commissions", "content", (
            _s("commissions", "beside"),
            _s("faq", "stacked"),
            _s("call_to_action", "accent"),
        )),
        PageRecipe("Contact", "/contact", "contact", (
            _s("contact_visit", "beside_photo"),
            _s("faq", "title_beside"),
        )),
    ),
    style_guide=(
        "The work comes first: large photos, shown whole, with generous white space around them. "
        "Pieces are presented one at a time or in calm grids, never crowded. "
        "Words are warm and personal, in the first person, short and concrete: what it is made of, "
        "how it is made, and who made it. Prices are stated plainly. Each page ends with one clear "
        "next step: see the work, ask about a piece, or get in touch."
    ),
)
