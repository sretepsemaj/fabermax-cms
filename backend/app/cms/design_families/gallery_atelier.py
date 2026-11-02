"""Gallery & Jeweler: a quiet, modern frame for fine work, not a customer's branding.

Warm white walls and soft black words so photos of art and jewelry carry the
colour; a fine serif for the name and headings, a clean geometric sans for
words and menus, small capitals in the menu with a line that slides under
each tab, pill buttons, and lively motion.
"""
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import SiteTheme

from .family import DesignFamily, FooterDesign

# Font keys the frontend knows (features/siteConfig/core/theme/fonts.ts); each loads its web font.
SERIF = "cormorant"
SANS = "jost"

GALLERY_ATELIER = DesignFamily(
    key="gallery_atelier", label="Gallery & Jeweler", version=1,
    description="Warm white walls, a fine serif and a clean sans, animated menu tabs and lively motion, "
                "so photos of art and jewelry carry the page.",
    header=HeaderNavReplace(
        layout_preset="logo-site-center-links-below-center", sticky=True, header_height="standard",
        brand_font_size="lg", brand_font_weight="medium", brand_letter_spacing="wide",
        nav_font_size="sm", nav_font_weight="medium", nav_text_transform="uppercase", nav_letter_spacing="wide",
        link_spacing="wide", show_bottom_border=True,
    ),
    footer=FooterDesign(
        layout_preset="centered_v2", show_site_name=True, show_page_links=True, show_tagline=True,
        show_top_border=False, link_layout="inline",
    ),
    theme=SiteTheme.model_validate({
        "fonts": {"primary": SANS, "brand": SERIF, "nav": SANS, "heading": SERIF},
        "colors": {
            "page": {"bg": "#fbf9f5", "panel": "#f2eee7", "text": "#1d1b18", "text_muted": "#6a6258", "border": "#e4ddd2"},
            "header": {"bg": "#fbf9f5", "text": "#1d1b18", "border": "#e4ddd2"},
            "footer": {"bg": "#1d1b18", "text": "#f3eee6", "border": "#4a443c"},
            "button": {"bg": "#1d1b18", "bg_hover": "#7a5c34", "text": "#fbf9f5", "text_hover": "#fbf9f5"},
            "palette": None,
        },
        "layout": {"container_width": "80rem", "content_width": "44rem"},
        "radius": {"card": "0.75rem", "button": "999px", "input": "0.5rem"},
        "scale": {"text_size": "standard", "contrast": "dramatic", "spacing": "comfortable", "motion": "lively"},
    }),
)
