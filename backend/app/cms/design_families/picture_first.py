"""Picture first: the palette and frame of the Picture first skin (skins/picture-first/).

A near-white wall and soft black words so the paintings carry the colour; a fine
serif for names and headings, a clean sans for words and menus, small capitals in
the menu. One quiet line of header (the name on the left, the pages on the right)
and a footer in the page's own colours.
"""
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import SiteTheme

from .family import DesignFamily, FooterDesign

SERIF = "cormorant"
SANS = "jost"

PICTURE_FIRST = DesignFamily(
    key="picture_first", label="Picture first", version=1,
    description="A near-white wall, a fine serif and a clean sans, one quiet line of header: the paintings carry the page.",
    header=HeaderNavReplace(
        layout_preset="logo-site-inline-split", sticky=True, header_height="compact",
        brand_font_size="md", brand_font_weight="medium", brand_letter_spacing="normal",
        nav_font_size="sm", nav_font_weight="normal", nav_text_transform="uppercase", nav_letter_spacing="wide",
        link_spacing="wide", show_bottom_border=True,
    ),
    footer=FooterDesign(
        layout_preset="centered_v2", show_site_name=True, show_page_links=True, show_tagline=True,
        show_top_border=True, link_layout="inline",
    ),
    theme=SiteTheme.model_validate({
        "fonts": {"primary": SANS, "brand": SERIF, "nav": SANS, "heading": SERIF},
        "colors": {
            "page": {"bg": "#fbfbf9", "panel": "#f1efea", "text": "#1f1e1c", "text_muted": "#6b6862", "border": "#e4e2dc"},
            "header": {"bg": "#fbfbf9", "text": "#1f1e1c", "border": "#e4e2dc"},
            "footer": {"bg": "#fbfbf9", "text": "#1f1e1c", "border": "#e4e2dc"},
            "button": {"bg": "#1f1e1c", "bg_hover": "#45423d", "text": "#fbfbf9", "text_hover": "#fbfbf9"},
            "palette": None,
        },
        "layout": {"container_width": "84rem", "content_width": "44rem"},
        "radius": {"card": "0.25rem", "button": "999px", "input": "0.5rem"},
        "scale": {"text_size": "standard", "contrast": "dramatic", "spacing": "comfortable", "motion": "subtle", "pictures": "whole"},
    }),
)
