"""Reviewed, reusable header/footer/theme combinations; no customer content."""
from .blueprint import BLUEPRINT
from .family import DesignFamily
from .gallery_atelier import GALLERY_ATELIER
from .picture_first import PICTURE_FIRST
from .trade_editorial import TRADE_EDITORIAL

DESIGN_FAMILIES: dict[str, DesignFamily] = {family.key: family for family in (TRADE_EDITORIAL, BLUEPRINT, GALLERY_ATELIER, PICTURE_FIRST)}

__all__ = ["DESIGN_FAMILIES", "DesignFamily"]
