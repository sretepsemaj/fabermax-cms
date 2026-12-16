"""Source structure retained for omission classification and nearby descriptions."""
from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser

VOID = {"img", "input", "br", "hr", "meta", "link", "source", "embed", "wbr"}
UNSUPPORTED = {"form", "video", "audio", "iframe", "object", "embed", "code", "table"}


@dataclass
class Node:
    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list[Node | str] = field(default_factory=list)

    def nodes(self) -> list[Node]:
        return [child for child in self.children if isinstance(child, Node)]

    def words(self) -> str:
        if self.tag in {"script", "style", "template", "noscript"}:
            return ""
        return " ".join(child.words() if isinstance(child, Node) else child for child in self.children).strip()

    def descendants(self) -> list[Node]:
        return [node for child in self.nodes() for node in [child, *child.descendants()]]

    def omission(self) -> str:
        classes = self.attrs.get("class", "").split()
        kinds = [c.removeprefix("sqs-block-") for c in classes if c.startswith("sqs-block-")]
        for kind in kinds:
            if kind in UNSUPPORTED:
                return kind
        if self.tag in UNSUPPORTED:
            return self.tag
        descendants = self.descendants()
        unknown = [kind for kind in kinds if kind not in {"content", "html", "text", "markdown", "image", "gallery", "spacer", "horizontalrule"}]
        # Containers whose children are blocks are layouts, not missing widgets.
        has_blocks = any(node.tag == "section" or any(c.startswith("sqs-block-") for c in node.attrs.get("class", "").split()) for node in descendants)
        media = any(node.tag in {"img", "video", "audio", "iframe", "embed", "object"} for node in descendants)
        placed_image = any(node.tag == "img" and any(node.attrs.get(key) for key in ("data-src", "data-image", "src")) for node in descendants)
        if unknown == ["website-component"] and (
                ("image" in kinds and placed_image) or any(kind in kinds for kind in ("html", "text", "markdown"))):
            # A known text/image block's component class is layout, not content.
            # Unsupported descendants still report their own omissions.
            unknown = []
        if unknown and not has_blocks and (self.words() or media):
            return unknown[0]
        if self.tag == "img" and not any(self.attrs.get(key) for key in ("data-src", "data-image", "src")):
            return "picture without source"
        if "image" in kinds and not placed_image:
            return "image"
        return ""


class Structure(HTMLParser):
    def __init__(self, html: str) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
        self.starts: list[Node] = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag, {k: v or "" for k, v in attrs})
        self.stack[-1].children.append(node)
        self.starts.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data: str) -> None:
        self.stack[-1].children.append(data)
