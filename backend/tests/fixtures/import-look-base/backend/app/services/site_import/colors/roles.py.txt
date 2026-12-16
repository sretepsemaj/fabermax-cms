"""Which of an old site's colors does what: its page, words, links, buttons,
header and footer, read from plain CSS rules. The last rule wins, as in a browser.

Squarespace 7.1 names its five colors outright (--white-hsl, --accent-hsl...);
older Squarespace templates, WordPress and hand-made sites are read by role.
"""
from __future__ import annotations

import re

from app.services.site_import.colors.css import (
    hsl_hex,
    is_colorful,
    parse_color,
    top_level_rules,
)

# Rules for things that are not the site's own look: the builder's cookie banner,
# share buttons, pop-ups and the like.
_NOISE = re.compile(
    r"cookie|tooltip|widget|config|announcement|lightbox|modal|popup|share|social|admin|cart|checkout|"
    r"newsletter|sqsp-|captcha|editor|toolbar|badge|disabled|error|alert|placeholder|selection",
)
_PAGE = {"html", "body", "html body", "#sitewrapper", "#canvas", "#page", "#site"}
_LINK = {"a", "a:link", "body a", "body a:link", "a:visited", "body a:visited"}
_HEADING = re.compile(r"^(body )?h[1-3]$")
_HEADER = re.compile(r"^(body )?(header|#header|\.header|\.site-header|#site-header|#masthead|\.masthead|\.header-inner)$")
_FOOTER = re.compile(r"^(body )?(footer|#footer|\.footer|\.site-footer|#site-footer|#colophon)$")
_BUTTON = re.compile(r"button|\.btn\b|\[type=.?submit")
# Squarespace 7.1's five named colors and the role each plays.
_SEVEN_ONE = {
    "--white-hsl": "sqs_white",
    "--black-hsl": "sqs_black",
    "--accent-hsl": "sqs_accent",
    "--lightaccent-hsl": "sqs_light_accent",
    "--darkaccent-hsl": "sqs_dark_accent",
}


def _background(value: str | None) -> str | None:
    return parse_color(value) if value else None


def colors_by_role(css: str, *, theme_color: str | None = None) -> dict[str, str]:
    """Role -> #rrggbb for each role the CSS shows. Roles: background, text,
    heading, link, link_hover, button, header, footer, theme_color, and sqs_*
    for Squarespace 7.1's named colors."""
    found: dict[str, str] = {}
    for selectors, declarations in top_level_rules(css):
        _seven_one(declarations, found)
        if any(_NOISE.search(selector) for selector in selectors):
            continue
        _by_role(selectors, declarations, found)
    if theme_color and (color := parse_color(theme_color)):
        found["theme_color"] = color
    return found


def _seven_one(declarations: dict[str, str], found: dict[str, str]) -> None:
    for name, role in _SEVEN_ONE.items():
        parts = re.findall(r"-?[\d.]+%?", declarations.get(name, ""))
        if len(parts) >= 3:
            found[role] = hsl_hex(*parts[:3])


def _by_role(selectors: list[str], declarations: dict[str, str], found: dict[str, str]) -> None:
    background = _background(declarations.get("background-color") or declarations.get("background"))
    ground = found.get("background", "#ffffff")
    color = parse_color(declarations["color"], over=ground) if "color" in declarations else None
    for selector in selectors:
        if selector in _PAGE:
            _set(found, "background", background)
            _set(found, "text", color)
        elif selector in _LINK:
            _set(found, "link", color)
        elif selector.endswith("a:hover") and not selector.startswith("body h"):
            _set(found, "link_hover", color)
        elif _HEADING.match(selector):
            _set(found, "heading", color)
        elif _HEADER.match(selector):
            _set(found, "header", background)
        elif _FOOTER.match(selector):
            _set(found, "footer", background)
        elif _BUTTON.search(selector) and ":" not in selector:
            _set(found, "button", background)


# A site's one real hue often shows only when a menu link is pointed at; a later
# rule for some other link (turning black) must not hide it. Plain links and
# headings follow the cascade: a builder's default blue is overridden, never shown.
_KEEP_HUE = {"link_hover"}


def _set(found: dict[str, str], role: str, color: str | None) -> None:
    if color is None:
        return
    if role in _KEEP_HUE and role in found and is_colorful(found[role]) and not is_colorful(color):
        return
    found[role] = color
