"""Colors and plain rules out of an old site's CSS, without a browser.

Only top-level rules are read: anything inside @media, @supports and the like
is for a screen size, a printer or a feature, not the site's own colors.
"""
from __future__ import annotations

import colorsys
import re

from app.services.site_config.palette.contrast import mix, normalize_hex

Declarations = dict[str, str]
Rule = tuple[list[str], Declarations]

_NAMED = {"white": "#ffffff", "black": "#000000"}
_TOKEN = re.compile(
    r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|\b(?:white|black)\b",
    re.IGNORECASE,
)
_NUMBER = re.compile(r"-?[\d.]+%?")
# Below this much opacity a color is treated as see-through, not a color.
_MIN_ALPHA = 0.05


def _channel(text: str, scale: float) -> float:
    return float(text[:-1]) / 100 * scale if text.endswith("%") else float(text)


def _alpha(text: str) -> float:
    return float(text[:-1]) / 100 if text.endswith("%") else float(text)


def parse_color(value: str, *, over: str = "#ffffff") -> str | None:
    """The first color in a CSS value as #rrggbb; a see-through one is laid over
    `over`. None for none, transparent or anything not understood."""
    match = _TOKEN.search(value or "")
    if match is None:
        return None
    token = match.group(0).lower()
    if token in _NAMED:
        return _NAMED[token]
    if token.startswith("#"):
        if len(token) == 9:
            alpha = int(token[7:9], 16) / 255
            return _over(token[:7], alpha, over)
        return normalize_hex(token)
    numbers = _NUMBER.findall(token)
    try:
        if token.startswith("rgb") and len(numbers) >= 3:
            red, green, blue = (_channel(part, 255) for part in numbers[:3])
            color = "#" + "".join(f"{round(min(255, max(0, part))):02x}" for part in (red, green, blue))
        elif token.startswith("hsl") and len(numbers) >= 3:
            color = hsl_hex(numbers[0], numbers[1], numbers[2])
        else:
            return None
        alpha = _alpha(numbers[3]) if len(numbers) >= 4 else 1.0
    except ValueError:
        return None
    return _over(color, alpha, over)


def hsl_hex(hue: str, saturation: str, lightness: str) -> str:
    """#rrggbb from CSS hsl parts such as "200", "50%", "40%"."""
    def fraction(text: str) -> float:
        return float(text.rstrip("%")) / 100

    red, green, blue = colorsys.hls_to_rgb(float(hue.rstrip("deg")) / 360 % 1, fraction(lightness), fraction(saturation))
    return "#" + "".join(f"{round(part * 255):02x}" for part in (red, green, blue))


def _over(color: str, alpha: float, ground: str) -> str | None:
    if alpha < _MIN_ALPHA:
        return None
    return color if alpha >= 1 else mix(color, ground, alpha)


def _without_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)


def top_level_rules(css: str) -> list[Rule]:
    """Each top-level rule as its selectors (lowercase, single spaces) and its
    declarations (property in lowercase, value without !important)."""
    text = _without_comments(css)
    rules: list[Rule] = []
    depth, start, selector = 0, 0, ""
    skipping = False
    for index, char in enumerate(text):
        if char == "{":
            if depth == 0:
                selector = text[start:index].strip()
                skipping = selector.startswith("@")
                start = index + 1
            depth += 1
        elif char == "}":
            depth -= 1
            if depth <= 0:
                depth = 0
                if not skipping and selector:
                    rules.append((_selectors(selector), _declarations(text[start:index])))
                skipping, start, selector = False, index + 1, ""
        elif char == ";" and depth == 0:
            # A statement such as @import or @charset.
            start = index + 1
    return rules


def _selectors(text: str) -> list[str]:
    return [" ".join(part.split()).lower() for part in text.split(",") if part.strip()]


def _declarations(text: str) -> Declarations:
    found: Declarations = {}
    for part in text.split(";"):
        name, colon, value = part.partition(":")
        if colon and name.strip():
            found[name.strip().lower()] = re.sub(r"!\s*important", "", value, flags=re.IGNORECASE).strip()
    return found


def is_colorful(color: str) -> bool:
    """A real hue, not a gray, a near-white or a near-black."""
    red, green, blue = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    _hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    return saturation >= 0.25 and 0.12 <= lightness <= 0.9 and max(red, green, blue) - min(red, green, blue) >= 0.15
