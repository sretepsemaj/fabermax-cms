"""Ready palettes: hand-made sets of the seven colors an owner can start from.
Each one passes the palette check (tests/services/site_config/palette/test_ready.py)."""
from __future__ import annotations

from typing import Any

from app.schemas.site_config import PALETTE_COLOR_KEYS
from app.services.site_config.palette.derive import worked_out_colors


def _palette(key: str, name: str, mode: str, colors: str) -> dict[str, Any]:
    # Colors in PALETTE_COLOR_KEYS order: background, surface, text, soft_text, brand, accent, dark.
    return {"key": key, "name": name, "mode": mode, "colors": dict(zip(PALETTE_COLOR_KEYS, colors.split(), strict=True))}


READY_PALETTES: tuple[dict[str, Any], ...] = (
    _palette("calm_linen", "Calm linen", "light", "#faf7f2 #f1ebe1 #2a2522 #6b625a #8a5a3b #5f7a61 #2a2522"),
    _palette("gallery_white", "Gallery white", "light", "#ffffff #f4f4f5 #18181b #52525b #18181b #b91c1c #18181b"),
    _palette("sea_glass", "Sea glass", "light", "#f6faf9 #e6f0ee #15302d #4b625f #0f766e #b45309 #123b37"),
    _palette("terracotta", "Terracotta", "light", "#fbf6f1 #f3e6da #2b1d16 #6e5a4d #b5482a #2f5d62 #2b1d16"),
    _palette("meadow", "Meadow", "light", "#f8faf3 #ebf0de #1f2a16 #59654c #4d7c0f #a16207 #1f2a16"),
    _palette("blush", "Blush", "light", "#fdf7f7 #f6e8e8 #2d1f24 #6e5a60 #be185d #6d5a8e #2d1f24"),
    _palette("ink_and_gold", "Ink and gold", "light", "#fbfaf6 #f1eee4 #1c1f2a #5d6070 #1e3a5f #b08a2e #1c1f2a"),
    _palette("lavender", "Lavender", "light", "#faf9fd #efedf7 #221d33 #605a73 #6d28d9 #0e7490 #221d33"),
    _palette("sunlit", "Sunlit", "light", "#fffdf5 #fbf3dc #2a2416 #6b6250 #c2410c #1d4ed8 #2a2416"),
    _palette("deep_forest", "Deep forest", "dark", "#10201b #183029 #eef3ef #a9bdb3 #6fbf8f #e0b25b #08130f"),
    _palette("midnight", "Midnight", "dark", "#0f1420 #182033 #eef1f7 #a7b0c4 #7aa2ff #f2a65a #080b12"),
    _palette("charcoal", "Charcoal", "dark", "#1a1a1a #262626 #f5f5f4 #b5b5b0 #e7c873 #d16b5a #0d0d0d"),
)

READY_PALETTE_KEYS = frozenset(palette["key"] for palette in READY_PALETTES)


def ready_palette_list() -> list[dict[str, Any]]:
    """Every ready palette as the admin shows it: name, light or dark, and the palette
    as it would be stored, with its worked-out colors."""
    return [
        {
            "key": ready["key"],
            "name": ready["name"],
            "mode": ready["mode"],
            "palette": {
                **ready["colors"],
                "source": "ready",
                "ready_key": ready["key"],
                "worked_out": worked_out_colors(ready["colors"]),
            },
        }
        for ready in READY_PALETTES
    ]
