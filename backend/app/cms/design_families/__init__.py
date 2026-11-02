"""Reviewed, reusable header/footer/theme combinations; no customer content."""
from .blueprint import BLUEPRINT
from .family import DesignFamily
from .trade_editorial import TRADE_EDITORIAL

DESIGN_FAMILIES: dict[str, DesignFamily] = {family.key: family for family in (TRADE_EDITORIAL, BLUEPRINT)}

__all__ = ["DESIGN_FAMILIES", "DesignFamily"]
