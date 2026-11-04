"""A layout's own CSS: checked rule by rule, then scoped to its section.

What gets through: plain selectors, @media (a screen named as in app/cms/screens.py,
(--laptop), becomes its query), and declarations from the
allowlist below. Values are numbers, keywords, and theme variables
(var(--site-...)), alone or inside calc/min/max/clamp/color-mix. There are
no raw colors (#fff, red) or fonts, so a theme change reaches every section,
and no url(), strings or !important. Every selector is put under the
section's own [data-slot-section="..."], so a layout can never style the
rest of the page.
"""
from __future__ import annotations

import re

import tinycss2
from tinycss2 import ast

from app.cms.screens import expand_screens
from app.cms.slot_layouts.errors import LayoutError

MAX_CSS = 8_000
PROPERTIES = {
    "display", "position", "inset", "top", "right", "bottom", "left", "z-index", "overflow", "overflow-x", "overflow-y",
    "flex", "flex-direction", "flex-wrap", "flex-grow", "flex-shrink", "flex-basis", "order",
    "grid-template-columns", "grid-template-rows", "grid-column", "grid-row", "grid-area", "grid-auto-flow",
    "grid-auto-rows", "grid-auto-columns", "gap", "row-gap", "column-gap",
    "align-items", "align-self", "align-content", "justify-items", "justify-self", "justify-content",
    "place-items", "place-self", "place-content",
    "margin", "margin-top", "margin-right", "margin-bottom", "margin-left", "margin-block", "margin-inline",
    "margin-block-start", "margin-block-end", "margin-inline-start", "margin-inline-end",
    "padding", "padding-top", "padding-right", "padding-bottom", "padding-left", "padding-block", "padding-inline",
    "padding-block-start", "padding-block-end", "padding-inline-start", "padding-inline-end",
    "width", "min-width", "max-width", "height", "min-height", "max-height", "aspect-ratio",
    "object-fit", "object-position",
    "color", "background", "background-color", "opacity",
    "border", "border-top", "border-right", "border-bottom", "border-left", "border-width", "border-style",
    "border-color", "border-radius", "outline", "outline-offset", "box-shadow",
    "font-size", "font-weight", "font-style", "font-family", "line-height", "letter-spacing", "text-align",
    "text-transform", "text-decoration", "text-underline-offset", "white-space", "text-wrap", "overflow-wrap", "list-style",
    "transform", "transition", "scroll-snap-type", "scroll-snap-align", "overscroll-behavior-x",
    # Fading a row in and out at its edges, hiding words but not from screen readers, and
    # turning a moving row the other way (Banner of pieces).
    "mask-image", "clip-path", "animation-direction",
}
_UNITS = {"px", "rem", "em", "%", "vw", "vh", "svh", "dvh", "ch", "fr", "deg", "s", "ms"}
_FUNCTIONS = {"var", "calc", "min", "max", "clamp", "color-mix", "repeat", "minmax", "translate", "translatex",
              "translatey", "scale", "rotate", "linear-gradient", "inset"}
# Keywords allowed anywhere except where a color or font is expected.
_COLOR_KEYWORDS = {"transparent", "currentcolor", "inherit", "in", "srgb", "oklab"}
_COLOR_PROPERTIES = {"color", "background", "background-color", "border-color", "outline", "border", "border-top", "border-right",
                     "border-bottom", "border-left", "box-shadow"}
# Named colors would break the theme; block the common ones in any property.
_NAMED_COLORS = {"white", "black", "red", "green", "blue", "yellow", "orange", "purple", "pink", "gray", "grey",
                 "brown", "teal", "navy", "olive", "maroon", "lime", "aqua", "fuchsia", "silver", "gold", "cyan", "magenta"}
_VAR_NAME = re.compile(r"--site-[a-z0-9-]+")


def scoped_css(css: str, scope: str) -> str:
    """The CSS, checked, with every selector under `scope` (such as [data-slot-section="sec_1"])."""
    if len(css) > MAX_CSS:
        raise LayoutError(f"a layout's CSS is at most {MAX_CSS} characters")
    rules = tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)
    return "\n".join(_rule(rule, scope) for rule in rules)


def _rule(rule: ast.Node, scope: str) -> str:
    if isinstance(rule, ast.ParseError):
        raise LayoutError(f"the CSS cannot be read: {rule.message}")
    if isinstance(rule, ast.AtRule):
        if rule.lower_at_keyword != "media" or rule.content is None:
            raise LayoutError(f"@{rule.at_keyword} is not allowed in a layout's CSS; only @media is")
        query = tinycss2.serialize(rule.prelude).strip()
        if not re.fullmatch(r"[a-z0-9 ():.,\-]+", query):
            raise LayoutError(f"@media {query} is not a plain media query")
        try:
            query = expand_screens(query)
        except ValueError as exc:
            raise LayoutError(str(exc)) from exc
        inner = tinycss2.parse_rule_list(rule.content, skip_comments=True, skip_whitespace=True)
        return f"@media {query} {{ " + " ".join(_rule(item, scope) for item in inner) + " }"
    if not isinstance(rule, ast.QualifiedRule):
        raise LayoutError("the CSS has something that is not a rule")
    selectors = [_selector(part, scope) for part in tinycss2.serialize(rule.prelude).split(",")]
    declarations = tinycss2.parse_blocks_contents(rule.content, skip_comments=True, skip_whitespace=True)
    body = "; ".join(_declaration(item) for item in declarations)
    return f"{', '.join(selectors)} {{ {body} }}"


def _selector(text: str, scope: str) -> str:
    selector = " ".join(text.split())
    if not selector or not re.fullmatch(r"[a-zA-Z0-9_\-.:#>+~ ()\[\]=\"*]+", selector):
        raise LayoutError(f'"{selector}" is not a plain selector')
    if "#" in selector:
        raise LayoutError(f'"{selector}": layouts style by class, not by id')
    if selector.startswith(":scope"):
        return scope + selector.removeprefix(":scope")
    return f"{scope} {selector}"


def _declaration(item: ast.Node) -> str:
    if isinstance(item, ast.ParseError):
        raise LayoutError(f"the CSS cannot be read: {item.message}")
    if not isinstance(item, ast.Declaration):
        raise LayoutError("a rule in a layout's CSS holds only property: value pairs")
    name = item.lower_name
    if name not in PROPERTIES:
        raise LayoutError(f'the property "{name}" is not allowed in a layout\'s CSS')
    if item.important:
        raise LayoutError(f'"{name}": !important is not allowed')
    _check_values(item.value, name)
    return f"{name}: {tinycss2.serialize(item.value).strip()}"


def _check_values(tokens: list[ast.Node], prop: str) -> None:
    for token in tokens:
        if isinstance(token, (ast.WhitespaceToken, ast.Comment)):
            continue
        if isinstance(token, ast.LiteralToken) and token.value in {",", "/", "*", "+", "-"}:
            continue
        if isinstance(token, (ast.NumberToken, ast.PercentageToken)):
            continue
        if isinstance(token, ast.DimensionToken):
            if token.lower_unit not in _UNITS:
                raise LayoutError(f'"{prop}": the unit "{token.unit}" is not allowed')
            continue
        if isinstance(token, ast.IdentToken):
            word = token.lower_value
            if word in _NAMED_COLORS or (prop in _COLOR_PROPERTIES and word not in _COLOR_KEYWORDS and not _is_border_word(word)):
                raise LayoutError(f'"{prop}": use a theme color, var(--site-color-...), not "{token.value}"')
            if prop == "font-family":
                raise LayoutError('"font-family": use a theme font, var(--site-font-...)')
            continue
        if isinstance(token, ast.FunctionBlock):
            _check_function(token, prop)
            continue
        if isinstance(token, ast.ParenthesesBlock):
            # Grouping inside calc(), such as calc((100% - var(--site-container-width)) / 2).
            _check_values(token.content, prop)
            continue
        if isinstance(token, ast.HashToken):
            raise LayoutError(f'"{prop}": use a theme color, var(--site-color-...), not #{token.value}')
        if isinstance(token, (ast.URLToken, ast.StringToken)):
            raise LayoutError(f'"{prop}": addresses and quoted text are not allowed in a layout\'s CSS')
        raise LayoutError(f'"{prop}" has a value a layout cannot use: {tinycss2.serialize([token]).strip()}')


def _check_function(token: ast.FunctionBlock, prop: str) -> None:
    name = token.lower_name
    if name not in _FUNCTIONS:
        raise LayoutError(f'"{prop}": {name}() is not allowed in a layout\'s CSS')
    if name == "var":
        first = next((t for t in token.arguments if not isinstance(t, ast.WhitespaceToken)), None)
        if not isinstance(first, ast.IdentToken) or not _VAR_NAME.fullmatch(first.value):
            raise LayoutError(f'"{prop}": var() takes a theme variable, such as var(--site-space-3)')
        return
    _check_values(token.arguments, prop)


def _is_border_word(word: str) -> bool:
    """Border and shadow values also hold styles and keywords, which are not colors."""
    return word in {"solid", "dashed", "dotted", "double", "none", "inset", "thin", "medium", "thick"}
