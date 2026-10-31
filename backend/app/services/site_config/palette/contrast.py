"""Color arithmetic for the palette: hex codes, mixing and contrast (WCAG 2)."""
from __future__ import annotations

import re

_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")

RGB = tuple[int, int, int]


def normalize_hex(value: object) -> str | None:
    """A color as lowercase #rrggbb, or None when it is not a hex code."""
    if not isinstance(value, str) or not _HEX.match(value.strip()):
        return None
    digits = value.strip()[1:].lower()
    if len(digits) == 3:
        digits = "".join(char * 2 for char in digits)
    return f"#{digits}"


def _rgb(hex_color: str) -> RGB:
    return int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)


def _hex(rgb: tuple[float, ...]) -> str:
    return "#" + "".join(f"{round(min(255, max(0, part))):02x}" for part in rgb)


def mix(color: str, other: str, amount: float) -> str:
    """`amount` of `color` into `other`, like CSS color-mix(in srgb, color amount, other)."""
    first, second = _rgb(color), _rgb(other)
    return _hex(tuple(a * amount + b * (1 - amount) for a, b in zip(first, second, strict=True)))


def luminance(color: str) -> float:
    def channel(value: int) -> float:
        part = value / 255
        return part / 12.92 if part <= 0.03928 else ((part + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(value) for value in _rgb(color))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: str, second: str) -> float:
    """From 1 (the same) to 21 (black on white)."""
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)
