"""Site starters: a business type's pages, each a recipe of templates and looks.

See orion/workflows/templates-plan.md (page recipes and site starters).
"""
from .blueprint import BLUEPRINT_ONE_PAGE
from .gallery_basic import GALLERY_BASIC
from .gallery_flow import GALLERY_FLOW
from .gallery_jeweler import GALLERY_JEWELER
from .maker_studio import MAKER_STUDIO
from .picture_first import PICTURE_FIRST
from .roofing import ROOFING
from .starter import PageRecipe, RecipeSection, SiteStarter, StyleLook

STARTERS: dict[str, SiteStarter] = {starter.key: starter for starter in (MAKER_STUDIO, ROOFING, BLUEPRINT_ONE_PAGE, GALLERY_JEWELER, GALLERY_FLOW, GALLERY_BASIC, PICTURE_FIRST)}
# The Style an import of a maker's site (one with a collection) is built from unless another is named.
DEFAULT_STARTER = GALLERY_FLOW.key

__all__ = ["DEFAULT_STARTER", "STARTERS", "PageRecipe", "RecipeSection", "SiteStarter", "StyleLook"]
