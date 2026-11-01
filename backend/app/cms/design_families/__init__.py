"""Reviewed, reusable header/footer/theme combinations; no customer content."""
from .family import DesignFamily
from .trade_editorial import TRADE_EDITORIAL

DESIGN_FAMILIES: dict[str, DesignFamily] = {TRADE_EDITORIAL.key: TRADE_EDITORIAL}

__all__ = ["DESIGN_FAMILIES", "DesignFamily"]
