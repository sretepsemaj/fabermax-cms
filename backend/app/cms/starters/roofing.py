"""Roofing page recipes, independent of any contractor's actual content.

This is a scaffold. Sample wording/images are reviewed separately before
creating a demonstration, and pages stay unpublished when applied.
"""
from .starter import PageRecipe, RecipeSection, SiteStarter, StyleLook


def _s(template: str, variant: str, *, opening: bool = False, scene: bool = False) -> RecipeSection:
    return RecipeSection(
        f"slot_section.{template}", variant, heading_level="h1" if opening else None,
        transition="scene" if scene else "none",
    )


ROOFING = SiteStarter(
    key="roofing",
    business_type="home_service",
    look=StyleLook(skin="trade_editorial"),
    label="Roofing — trade editorial",
    pages=(
        PageRecipe("Home", "/", "home", (
            _s("hero", "editorial", opening=True, scene=True), _s("card_row", "three_across", scene=True),
            _s("gallery_strip", "editorial", scene=True), _s("process", "numbers", scene=True),
            _s("call_to_action", "accent", scene=True),
        ), in_menu=False),
        PageRecipe("Services", "/services", "content", (
            _s("text", "article", opening=True), _s("card_row", "three_across"), _s("call_to_action", "soft"),
        )),
        PageRecipe("Roof repair", "/services/roof-repair", "content", (
            _s("hero", "editorial", opening=True, scene=True), _s("feature_split", "photo_right", scene=True),
            _s("process", "numbers", scene=True), _s("faq", "title_beside", scene=True), _s("call_to_action", "accent", scene=True),
        ), in_menu=False),
        PageRecipe("Projects", "/projects", "content", (
            _s("text", "article", opening=True), _s("gallery_strip", "editorial"), _s("call_to_action", "soft"),
        )),
        PageRecipe("About", "/about", "content", (
            _s("feature_split", "photo_left", opening=True), _s("process", "numbers"), _s("call_to_action", "soft"),
        )),
        PageRecipe("Planning a roofing enquiry", "/guides/planning-a-roofing-enquiry", "content", (
            _s("text", "article", opening=True), _s("text", "title_beside"),
            _s("text", "title_beside"), _s("text", "title_beside"), _s("call_to_action", "soft"),
        ), in_menu=False),
        # Content page, intentionally no live contact form in the scaffold.
        PageRecipe("Contact", "/contact", "content", (
            _s("text", "article", opening=True), _s("faq", "stacked"),
        )),
    ),
    style_guide=(
        "A practical, confident trade website: clear headings, readable paragraphs, generous spacing and "
        "restrained corners. Show the service, process and next step without repetition. "
        "Use original wording and owned or licensed images. Demonstrations must be clearly labelled fictional; "
        "never invent reviews, credentials, warranties or years in business. Review each page's title and "
        "description against its actual content. Preserve useful service URLs in authorised migrations."
    ),
)
