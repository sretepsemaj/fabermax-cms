"""Conservative role-based look reading, without executing or installing old CSS."""
from __future__ import annotations

import json
from importlib.resources import files
from urllib.parse import urljoin

from app.services.site_config.fonts import CATALOGUE, _normalized
from app.services.site_import.look_css import LookStyles
from app.services.site_import.look_page import LookPage

_LOOKALIKES = json.loads(files(__package__).joinpath("font_lookalikes.json").read_text(encoding="utf-8"))


def font_choice(value: str) -> tuple[str, str]:
    """Match the named face/stack, not an incidental later family in its fallback list."""
    family = _normalized(value.split(",")[0])
    names = {_normalized(value), family}
    for font in CATALOGUE:
        aliases = [font["key"], font["label"], font["stack"], font.get("family", ""),
                   font["stack"].split(",")[0], *font.get("aliases", [])]
        if names.intersection(_normalized(alias) for alias in aliases if alias):
            return font["key"], f"Catalogue match: {font['label']}"
    for name, key in _LOOKALIKES.items():
        if family.replace("-", " ") == _normalized(name):
            return key, f"{key}: free lookalike of {name}"
    lower = value.lower()
    category = "sans" if "sans" in lower else "serif" if "serif" in lower else "display" if any(x in lower for x in ("display", "cursive", "fantasy", "script")) else "sans"
    key = {"serif": "georgia", "sans": "system-sans", "display": "rubik-storm"}[category]
    if not any(font["key"] == key for font in CATALOGUE):
        key = next(font["key"] for font in CATALOGUE if font["category"] == category)
    return key, f"Unavailable family {value}; nearest listed {category} alternative by generic category: {key}" + (" (category unknown; safe sans default)" if not any(x in lower for x in ("sans", "serif", "display", "cursive", "fantasy", "script")) else "")


def read_roles(home: str, css: str, base: str) -> dict:
    sheet = LookStyles(css)
    page = LookPage(home, sheet)
    header = page.header()
    title_node, words, image = page.branding(header)
    role_nodes, nav = page.role_nodes(header, words)
    roles = {role: dict(page.style(nodes[0])) if nodes else {} for role, nodes in role_nodes.items()}
    roles["header"] = page.layout_style(header, title_node or image, nav)
    for gap in ("gap", "column-gap"):
        if gap in page.style(nav):
            roles["nav"][gap] = page.style(nav)[gap]
    fonts = {}
    for role, nodes in role_nodes.items():
        readings = [page.style(n).get("font-family") for n in nodes]
        families = list(dict.fromkeys(f for f in readings if f))
        found = families[0] if len(families) == 1 and None not in readings else None
        if found:
            reason = "Family on visible role element"
        elif len(families) > 1:
            reason = "No reliable role family; ambiguous visible families: " + ", ".join(families)
        elif families:
            reason = f"No reliable role family; {families[0]} on only some visible words"
        else:
            reason = "No reliable role family"
            if sheet.faces:
                reason += ("; ambiguous declared families: " if len(sheet.faces) > 1 else "; unused declared family: ") + ", ".join(sheet.faces)
        fonts[role] = {"found": found, "reason": reason}
    title, transforms = page.title_text(title_node) if title_node else (None, set())
    title_reason = "Read from the visible old header title" if title else "No visible site title in the old header"
    if transforms:
        title_reason += "; visible case recovered from explicit " + ", ".join(sorted(transforms)) + " rule"
        if "capitalize" in transforms:
            title_reason += "; word-capitalization approximation"
    logo = None
    if image:
        logo = {"url": urljoin(base + "/", image.attrs.get("data-src") or image.attrs["src"]), "alt": image.attrs.get("alt", "")}
    return {"fonts": fonts, "roles": roles, "title": title, "title_reason": title_reason,
            "page_title": page.page_title, "logo": logo}
