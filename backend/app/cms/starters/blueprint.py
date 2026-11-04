"""The Blueprint one-page recipe. Design references, not customer content."""
from .starter import PageRecipe, RecipeSection, SiteStarter, StyleLook

BLUEPRINT_ONE_PAGE = SiteStarter(
    key="blueprint_one_page", label="Blueprint — one-page business", business_type="home_service",
    look=StyleLook(skin="blueprint"),
    pages=(PageRecipe("Home", "/", "home", (
        RecipeSection("slot_section.hero", "panorama", heading_level="h1"),
        RecipeSection("slot_section.service_overview", "columns", anchor="services", nav_label="Services"),
        RecipeSection("slot_section.gallery_strip", "contrast", anchor="work", nav_label="Work"),
        RecipeSection("slot_section.process_overview", "photo_left", anchor="approach", nav_label="Approach"),
        RecipeSection("slot_section.enquiry_intro", "band", anchor="enquiry", nav_label="Enquiry information"),
    ), in_menu=False),),
    style_guide=(
        "A brand-led website: a prominent logo or business name, a panoramic opening photograph, bold readable headings, "
        "concise service summaries, a contrasting work showcase and a clear next step. Preserve the customer's own brand "
        "and use only approved images and factual copy. Use the family's named theme values rather than local colours. "
        "The closing enquiry introduction is informational; it is not a working contact form. "
        "Write page-specific metadata from the actual content, never another customer's text."
    ),
)
