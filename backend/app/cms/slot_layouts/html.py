"""Compiling a layout's HTML into a tree of allowed elements with named slots.

    <section class="fm-section fm-split">
      <img data-slot="photo" data-kind="image">
      <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
      <ul data-slot="steps" data-kind="list"><li><p data-slot="text" data-kind="text"></p></li></ul>
    </section>

Rules: only the tags and attributes below; no text of its own (words are
slots, so people can always edit them); slots are empty, except lists and
collections, which hold exactly one element repeated for each item.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any, Literal, cast

from app.cms.slot_layouts.errors import LayoutError

SlotKind = Literal["text", "rich_text", "image", "link", "list", "collection"]
SLOT_KINDS: tuple[SlotKind, ...] = ("text", "rich_text", "image", "link", "list", "collection")
REPEATING: tuple[SlotKind, ...] = ("list", "collection")
# What a collection item offers its template: the piece's own fields, its category's
# name, and its details line (what it is made of, as "Pastel").
COLLECTION_FIELDS: dict[str, SlotKind] = {
    "title": "text", "price": "text", "description": "rich_text", "image": "image", "link": "link",
    "category": "text", "details": "text",
}

_CONTAINERS = {"section", "div", "header", "footer", "article", "aside", "figure", "figcaption", "blockquote", "ul", "ol", "li",
               # A fold-out the browser opens and closes by itself, without scripts.
               "details", "summary"}
_TEXT = {"h2", "h3", "h4", "p", "span", "strong", "em"}
_VOID = {"img", "hr", "br"}
ALLOWED_TAGS = _CONTAINERS | _TEXT | _VOID | {"a"}
# The slot kinds each tag can carry.
_KIND_TAGS: dict[SlotKind, set[str]] = {
    "text": _TEXT | {"figcaption", "blockquote", "li", "div", "summary"},
    "rich_text": {"div", "p", "blockquote", "figcaption"},
    "image": {"img"},
    "link": {"a"},
    "list": {"ul", "ol", "div", "section"},
    "collection": {"ul", "ol", "div", "section"},
}
_NAME = re.compile(r"[a-z][a-z0-9_]{0,39}")
_CLASS = re.compile(r"[a-zA-Z_][a-zA-Z0-9_-]{0,59}")
MAX_SOURCE = 20_000
MAX_ELEMENTS = 300


@dataclass
class Node:
    tag: str
    classes: list[str] = field(default_factory=list)
    slot: dict[str, str] | None = None
    aria_hidden: bool = False
    children: list[Node] = field(default_factory=list)

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {"tag": self.tag, "classes": self.classes, "children": [c.to_json() for c in self.children]}
        if self.slot:
            data["slot"] = self.slot
        if self.aria_hidden:
            data["aria_hidden"] = True
        return data


class _Reader(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node(tag="root")
        self.stack = [self.root]
        self.count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in ALLOWED_TAGS:
            raise LayoutError(f"<{tag}> is not allowed in a layout")
        self.count += 1
        if self.count > MAX_ELEMENTS:
            raise LayoutError(f"a layout has at most {MAX_ELEMENTS} elements")
        node = Node(tag=tag)
        values = {}
        for name, value in attrs:
            if name not in {"class", "data-slot", "data-kind", "aria-hidden"}:
                raise LayoutError(f'the attribute {name}="..." is not allowed in a layout (on <{tag}>)')
            values[name] = (value or "").strip()
        for cls in values.get("class", "").split():
            if not _CLASS.fullmatch(cls):
                raise LayoutError(f'"{cls}" is not a valid class name')
            node.classes.append(cls)
        node.aria_hidden = values.get("aria-hidden") == "true"
        if "data-slot" in values or "data-kind" in values:
            node.slot = _slot(tag, values.get("data-slot", ""), values.get("data-kind", ""))
        elif tag in {"img", "a"}:
            raise LayoutError(f"<{tag}> must be a slot: images and links come from the content")
        self.stack[-1].children.append(node)
        if tag not in _VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.stack.pop()

    def handle_endtag(self, tag: str) -> None:
        if tag in _VOID:
            return
        if len(self.stack) < 2 or self.stack[-1].tag != tag:
            raise LayoutError(f"</{tag}> does not close the element it should")
        self.stack.pop()

    def handle_data(self, data: str) -> None:
        if data.strip():
            raise LayoutError(f'a layout has no text of its own ("{data.strip()[:40]}"): words go in slots')

    def handle_comment(self, data: str) -> None:
        return

    def handle_decl(self, decl: str) -> None:
        raise LayoutError("a layout is a fragment, without <!DOCTYPE>")


def _slot(tag: str, name: str, kind: str) -> dict[str, str]:
    if not _NAME.fullmatch(name):
        raise LayoutError(f'data-slot="{name}" must be a short name such as title or main_photo')
    if kind not in SLOT_KINDS:
        raise LayoutError(f'data-kind="{kind}" must be one of {", ".join(SLOT_KINDS)}')
    if tag not in _KIND_TAGS[cast(SlotKind, kind)]:
        raise LayoutError(f"a {kind} slot cannot be a <{tag}>")
    return {"name": name, "kind": kind}


@dataclass
class CompiledLayout:
    tree: list[dict[str, Any]]
    # The slots, in order: {"name", "kind"}, with "fields" for lists and collections.
    slots: list[dict[str, Any]]


def compile_layout(source: str) -> CompiledLayout:
    if len(source) > MAX_SOURCE:
        raise LayoutError(f"a layout is at most {MAX_SOURCE} characters")
    reader = _Reader()
    reader.feed(source)
    reader.close()
    if len(reader.stack) != 1:
        raise LayoutError(f"<{reader.stack[-1].tag}> is never closed")
    if not reader.root.children:
        raise LayoutError("the layout is empty")
    slots = _check_slots(reader.root.children, inside=None)
    return CompiledLayout(tree=[node.to_json() for node in reader.root.children], slots=slots)


def _check_slots(nodes: list[Node], inside: SlotKind | None) -> list[dict[str, Any]]:
    """The slots in these nodes, in order, checked: unique names, nothing inside a plain slot."""
    found: list[dict[str, Any]] = []
    for node in nodes:
        found.extend(_slots_of(node, inside))
    names = [slot["name"] for slot in found]
    duplicate = next((name for name in names if names.count(name) > 1), None)
    if duplicate:
        raise LayoutError(f'two slots are called "{duplicate}"')
    return found


def _slots_of(node: Node, inside: SlotKind | None) -> list[dict[str, Any]]:
    if node.slot is None:
        return _check_slots(node.children, inside) if node.children else []
    kind = node.slot["kind"]
    name = node.slot["name"]
    if kind in REPEATING:
        if inside is not None:
            raise LayoutError(f'the {kind} slot "{name}" cannot sit inside another list or collection')
        if len(node.children) != 1:
            raise LayoutError(f'the {kind} slot "{name}" holds exactly one element, repeated for each item')
        fields = _check_slots(node.children, inside=cast(SlotKind, kind))
        if kind == "collection":
            for item in fields:
                if COLLECTION_FIELDS.get(item["name"]) != item["kind"]:
                    allowed = ", ".join(f"{n} ({k})" for n, k in COLLECTION_FIELDS.items())
                    raise LayoutError(f'a collection item offers {allowed}, not "{item["name"]}" ({item["kind"]})')
        return [{"name": name, "kind": kind, "fields": fields}]
    if node.children:
        raise LayoutError(f'the slot "{name}" is filled from the content, so it stays empty in the layout')
    return [{"name": name, "kind": kind}]
