"""Site starters: a business type's pages, each a recipe of templates and looks.

See orion/workflows/templates-plan.md (page recipes and site starters).
"""
from .maker_studio import MAKER_STUDIO
from .starter import PageRecipe, RecipeSection, SiteStarter

STARTERS: dict[str, SiteStarter] = {starter.key: starter for starter in (MAKER_STUDIO,)}

__all__ = ["STARTERS", "PageRecipe", "RecipeSection", "SiteStarter"]
