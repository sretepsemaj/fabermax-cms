"""Blueprint: the approved brand-led composition, without any business identity."""
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import SiteTheme

from .family import DesignFamily, FooterDesign

BLUEPRINT = DesignFamily(
    key="blueprint", label="Blueprint", version=1,
    description="A bold, logo-led family with panoramic photography, contrasting work sections and a clear enquiry introduction.",
    header=HeaderNavReplace(
        layout_preset="brand_action", sticky=True, header_height="xtall", brand_max_logo_height="xl",
        brand_font_weight="bold", nav_font_weight="semibold", link_spacing="wide", show_bottom_border=False,
    ),
    footer=FooterDesign(
        layout_preset="brand_navigation", show_logo=True, show_site_name=True, logo_max_height="lg",
        show_page_links=True, show_tagline=True, show_top_border=False, link_layout="inline",
    ),
    theme=SiteTheme.model_validate({
        "fonts": {"primary": "Arial, Helvetica, sans-serif", "brand": "Arial, Helvetica, sans-serif", "nav": "Arial, Helvetica, sans-serif"},
        "colors": {
            "page": {"bg": "#f7f9fc", "panel": "#e8eef7", "text": "#102750", "text_muted": "#425674", "border": "#cad5e3"},
            "header": {"bg": "#23368c", "text": "#ffffff", "border": "#23368c"},
            "footer": {"bg": "#0b1d40", "text": "#ffffff", "border": "#3d5070"},
            "button": {"bg": "#47d7d3", "bg_hover": "#81e7e4", "text": "#081a36", "text_hover": "#081a36"},
            "palette": None,
        },
        "layout": {"container_width": "78rem", "content_width": "46rem"},
        "radius": {"card": "0.25rem", "button": "0.15rem", "input": "0.25rem"},
        "scale": {"text_size": "standard", "contrast": "dramatic", "spacing": "comfortable", "motion": "none"},
    }),
)
