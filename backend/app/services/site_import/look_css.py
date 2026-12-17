"""Read a small static subset of CSS for the look reader. No imports or font URLs.

Match type, class, id, simple attribute, universal and :root selectors, including compounds and
child/descendant combinators. Ignore unsupported selectors rather than broadening them.
"""
from __future__ import annotations

import re
from collections import defaultdict

import tinycss2
from tinycss2 import ast

from app.services.site_import.squarespace.fidelity_structure import Node

_INHERITED = {"font-family", "text-transform", "letter-spacing", "font-size", "font-weight", "text-align", "visibility"}
_PROPERTIES = _INHERITED | {"flex-direction", "justify-content", "gap", "column-gap", "display"}
_ATTR = r'''\[[\w-]+(?:=(?:[\w-]+|"[\w-]+"|'[\w-]+'))?\]'''
_TOKEN = rf"(?:[.#][\w-]+|:root|{_ATTR})"
_COMPOUND = re.compile(rf"(?:[a-zA-Z][\w-]*|\*)?(?:{_TOKEN})*")


def _selector_list(prelude):
    # Only a top-level comma separates selectors (not commas in :is(), etc.).
    group = []
    for token in prelude:
        if token.type == "literal" and token.value == ",":
            yield tinycss2.serialize(group)
            group = []
        else:
            group.append(token)
    yield tinycss2.serialize(group)


def _selector(text):
    parts = re.split(r"(\s*>\s*|\s+)", text.strip())
    if len(parts) > 31 or any(not part or not _COMPOUND.fullmatch(part) for part in parts[::2]):
        return None
    compounds = [tuple(m.group().replace('"', '').replace("'", '') for m in re.finditer(rf"{_TOKEN}|[\w-]+|\*", part)) for part in parts[::2]]
    tokens = [token for group in compounds for token in group]
    specificity = (sum(t.startswith("#") for t in tokens), sum(t.startswith((".", ":", "[")) for t in tokens),
                   sum(t[0].isalpha() for t in tokens))
    return compounds, [c.strip() == ">" for c in parts[1::2]], specificity


def _declarations(content):
    for decl in tinycss2.parse_blocks_contents(content, skip_whitespace=True, skip_comments=True):
        if isinstance(decl, ast.Declaration) and (decl.lower_name in _PROPERTIES or decl.name.startswith("--")):
            yield (decl.name if decl.name.startswith("--") else decl.lower_name,
                   tinycss2.serialize(decl.value).strip(), decl.important)


def _resolve(value, variables, depth=0):
    if len(value) > 4096 or depth > 8:
        return ""
    if "var(" not in value:
        return value
    result = ""
    for token in tinycss2.parse_component_value_list(value):
        if isinstance(token, ast.FunctionBlock) and token.lower_name == "var":
            name, _, fallback = tinycss2.serialize(token.arguments).partition(",")
            part = _resolve(variables.get(name.strip(), ""), variables, depth + 1)
            if not part:
                part = _resolve(fallback.strip(), variables, depth + 1)
            if not part:
                return ""
        else:
            part = token.serialize()
        result += part
        if len(result) > 4096:
            return ""
    return result if "var(" not in result else ""


class LookStyles:
    def __init__(self, css: str):
        self.rules = defaultdict(list)
        self.faces: list[str] = []
        self.attributes: set[str] = set()
        for order, rule in enumerate(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)):
            if isinstance(rule, ast.AtRule) and rule.lower_at_keyword == "font-face" and rule.content:
                for name, value, _ in _declarations(rule.content):
                    if name == "font-family" and value not in self.faces:
                        self.faces.append(value)
            if not isinstance(rule, ast.QualifiedRule):
                continue
            declarations = list(_declarations(rule.content))
            if not declarations:
                continue
            for text in _selector_list(rule.prelude):
                if parsed := _selector(text):
                    groups, direct, weight = parsed
                    self.attributes.update(t[1:-1].split("=", 1)[0] for g in groups for t in g if t.startswith("["))
                    self.rules[groups[-1][-1]].append((groups, direct, weight, order, declarations))

    def tokens(self, node: Node) -> set[str]:
        tokens = {"*", node.tag, *("." + c for c in node.attrs.get("class", "").split())}
        if node.tag == "html":
            tokens.add(":root")
        if node.attrs.get("id"):
            tokens.add("#" + node.attrs["id"])
        for key in self.attributes.intersection(node.attrs):
            tokens.update((f"[{key}]", f"[{key}={node.attrs[key]}]"))
        return tokens

    def compute(self, node: Node, lineage: list[set[str]], parent: dict[str, str], inherited_vars: dict[str, str]):
        """Lineage contains each element's selector tokens, outermost first."""
        cascade = {}
        for token in lineage[-1]:
            for groups, direct, weight, order, declarations in self.rules[token]:
                if not _matches(groups, direct, lineage):
                    continue
                for name, value, important in declarations:
                    rank = (important, False, weight, order)
                    if name not in cascade or rank >= cascade[name][0]:
                        cascade[name] = (rank, value)
        if inline := node.attrs.get("style"):
            for name, value, important in _declarations(inline):
                rank = (important, True, (0, 0, 0), 0)
                if name not in cascade or rank >= cascade[name][0]:
                    cascade[name] = (rank, value)
        variables = inherited_vars
        local = {k: v for k, (_, v) in cascade.items() if k.startswith("--")}
        if local:
            scope = inherited_vars | local
            variables = inherited_vars | {k: _resolve(v, scope) for k, v in local.items()}
        style = {k: v for k, v in parent.items() if k in _INHERITED}
        for key, (_, value) in cascade.items():
            if key.startswith("--"):
                continue
            value = _resolve(value, variables)
            if value == "inherit":
                if key in parent:
                    style[key] = parent[key]
                continue
            if (key in _INHERITED and value == "unset") or not value:
                continue
            if value in {"initial", "unset", "revert", "revert-layer"}:
                style.pop(key, None)
            else:
                style[key] = value
        return style, variables


def _matches(groups, direct, lineage):
    """Track viable ancestors; do not backtrack exponentially on nested wrappers."""
    if not all(token in lineage[-1] for token in groups[-1]):
        return False
    positions = {len(lineage) - 1}
    for group, child in zip(reversed(groups[:-1]), reversed(direct), strict=True):
        ancestors = {p - 1 for p in positions if p} if child else range(max(positions))
        positions = {p for p in ancestors if all(token in lineage[p] for token in group)}
        if not positions:
            return False
    return True
