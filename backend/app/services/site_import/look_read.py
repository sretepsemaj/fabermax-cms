"""Conservative role-based look reading, without executing or installing old CSS."""
from __future__ import annotations

import re
from urllib.parse import urljoin

from app.services.site_config.fonts import CATALOGUE, _normalized
from app.services.site_import.colors.css import _without_comments, top_level_rules
from app.services.site_import.colors.roles import _NOISE
from app.services.site_import.squarespace.fidelity_structure import Structure

BRAND = re.compile(r"logo|site[-_]?title|site[-_]?name|header-title", re.IGNORECASE)
NAV = re.compile(r"\bnav\b|navigation|main-nav", re.IGNORECASE)
VARIABLES = {"primary": "--body-font-font-family", "heading": "--heading-font-font-family",
             "brand": "--site-title-font-font-family", "nav": "--navigation-font-font-family"}


def font_choice(value: str) -> tuple[str, str]:
    """Only catalogue names can escape this reader; category fallback is deterministic."""
    names = [_normalized(value), _normalized(value.split(",")[0])]
    for font in CATALOGUE:
        aliases = [font["key"], font["label"], font["stack"], font.get("family", ""),
                   font["stack"].split(",")[0], *font.get("aliases", [])]
        if any(name in {_normalized(alias) for alias in aliases if alias} for name in names):
            return font["key"], ""
    lower = value.lower()
    category = "sans" if "sans" in lower else "serif" if "serif" in lower else "display" if any(x in lower for x in ("display", "cursive", "fantasy", "script")) else "sans"
    key = {"serif": "georgia", "sans": "system-sans", "display": "rubik-storm"}[category]
    if not any(font["key"] == key for font in CATALOGUE):
        key = next(font["key"] for font in CATALOGUE if font["category"] == category)
    return key, f"Unavailable family {value}; nearest listed {category} alternative by generic category: {key}" + (" (category unknown; safe sans default)" if not any(x in lower for x in ("sans", "serif", "display", "cursive", "fantasy", "script")) else "")


def read_roles(home: str, css: str, base: str) -> dict:
    tree = Structure(home)
    rules = top_level_rules(css)
    variables = {key: value for _, declarations in rules for key, value in declarations.items() if key.startswith("--")}
    roles: dict[str, dict[str, str]] = {key: {} for key in ["primary", "heading", "brand", "nav", "header"]}
    selectors: dict[str, str] = {}
    # Role-specific selectors are kept separately, never overwritten by body fallback.
    for select, declarations in rules:
        for selector in select:
            if _NOISE.search(selector):
                continue
            role = ("brand" if BRAND.search(selector) else "nav" if NAV.search(selector)
                    else "heading" if re.fullmatch(r"(?:body\s+)?h[1-3]", selector)
                    else "primary" if selector in {"html", "body", "p", "body p", "html body"}
                    else "header" if re.fullmatch(r"(?:body )?(?:header|[.#](?:site-)?header)(?:-inner)?", selector) else None)
            if role:
                roles[role].update(declarations)
                selectors[role] = selector
    brand_nodes = [node for node in tree.starts if BRAND.search(node.attrs.get("class", "") + " " + node.attrs.get("id", ""))]
    for node in tree.starts:
        role = "brand" if node in brand_nodes else "nav" if node.tag == "nav" else "header" if node.tag == "header" else "primary" if node.tag == "body" else None
        if role and node.attrs.get("style"):
            inline = top_level_rules("inline{" + node.attrs["style"] + "}")
            if inline:
                roles[role].update(inline[0][1])
                selectors[role] = "inline style"
    def resolve(value: str) -> str:
        for _ in range(8):
            new = re.sub(r"var\((--[\w-]+)(?:,\s*([^()]*))?\)", lambda m: variables.get(m[1], m[2] or ""), value)
            if new == value:
                break
            value = new
        return value if "var(" not in value else ""
    for declarations in roles.values():
        for key, value in declarations.items():
            declarations[key] = resolve(value)
    faces = list(dict.fromkeys(match[1].strip().strip("\"'") for match in re.finditer(r"@font-face\s*\{[^}]*?font-family\s*:\s*([^;}]+)", _without_comments(css), re.IGNORECASE)))
    fonts = {}
    for role, variable in VARIABLES.items():
        value = roles[role].get("font-family") or resolve(variables.get(variable, ""))
        reason = ""
        if not value and roles["primary"].get("font-family"):
            value = roles["primary"]["font-family"]
            reason = "Role rule absent; inherited body family"
        if not value and len(faces) == 1:
            value = faces[0]
            reason = "Role rule absent; sole declared @font-face family fallback (font files not fetched)"
        if not value:
            reason = "No reliable role family" + ("; ambiguous declared families: " + ", ".join(faces) if faces else "")
        fonts[role] = {"found": value or None, "reason": reason, "selector": selectors.get(role)}
    titles = list(dict.fromkeys(" ".join(node.words().split()) for node in brand_nodes if node.words()))
    logos = [child for node in brand_nodes for child in [node, *node.descendants()] if child.tag == "img"]
    logo = next(({"url": urljoin(base + "/", node.attrs.get("data-src") or node.attrs.get("src", "")),
                  "alt": node.attrs.get("alt", "")} for node in logos if node.attrs.get("data-src") or node.attrs.get("src")), None)
    title = titles[0] if len(titles) == 1 else None
    title_reason = "" if title else "Visible site title absent or ambiguous; metadata is not a visible title"
    transform = roles["brand"].get("text-transform")
    if title and transform in {"uppercase", "lowercase", "capitalize"}:
        title = title.upper() if transform == "uppercase" else title.lower() if transform == "lowercase" else title.title()
        title_reason = f"Visible title case recovered from explicit {transform} rule; saved as text, not template CSS"
        if transform == "capitalize":
            title_reason += "; word-capitalization approximation"
    return {"fonts": fonts, "roles": roles, "title": title,
            "title_reason": title_reason,
            "logo": logo, "selectors": selectors}
