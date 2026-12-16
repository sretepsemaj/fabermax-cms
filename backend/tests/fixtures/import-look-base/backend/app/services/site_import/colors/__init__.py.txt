"""An old site's colors, read from its CSS and worn by a design family (E1)."""
from app.services.site_import.colors.apply import (
    dress_in_old_colors_db,
    old_colors_lines,
)
from app.services.site_import.colors.palette import palette_from_old_site, theme_colors
from app.services.site_import.colors.read import read_old_site_colors

__all__ = [
    "dress_in_old_colors_db",
    "old_colors_lines",
    "palette_from_old_site",
    "read_old_site_colors",
    "theme_colors",
]
