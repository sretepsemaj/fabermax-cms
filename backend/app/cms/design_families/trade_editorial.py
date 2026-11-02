"""A coordinated starting point for trades, not a customer's branding."""
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import SiteTheme

from .family import DesignFamily, FooterDesign

TRADE_EDITORIAL = DesignFamily(
    key="trade_editorial",
    label="Trade editorial",
    header=HeaderNavReplace(
        layout_preset="theme_inline_split", sticky=True, header_height="standard",
        brand_font_weight="bold", nav_font_weight="medium", link_spacing="wide",
        show_bottom_border=True,
    ),
    footer=FooterDesign(
        layout_preset="columns_v2", brand_layout="stacked", link_layout="stacked",
        show_tagline=True, show_page_links=True, show_top_border=False,
    ),
    theme=SiteTheme.model_validate({
        "fonts": {"primary": "Arial, Helvetica, sans-serif", "brand": "Arial, Helvetica, sans-serif",
                  "nav": "Arial, Helvetica, sans-serif"},
        "colors": {
            "page": {"bg": "#faf8f4", "panel": "#efece5", "text": "#202c32", "text_muted": "#526169", "border": "#d4d9d8"},
            "header": {"bg": "#faf8f4", "text": "#202c32", "border": "#d4d9d8"},
            "footer": {"bg": "#202c32", "text": "#faf8f4", "border": "#526169"},
            "button": {"bg": "#963e26", "bg_hover": "#78311e", "text": "#ffffff", "text_hover": "#ffffff"},
            # Clear an old palette explicitly when applying these coordinated colours.
            "palette": None,
        },
        "layout": {"container_width": "76rem", "content_width": "46rem"},
        "radius": {"card": "0.5rem", "button": "0.25rem", "input": "0.25rem"},
        "scale": {"text_size": "standard", "contrast": "dramatic", "spacing": "airy", "motion": "subtle"},
    }),
)
