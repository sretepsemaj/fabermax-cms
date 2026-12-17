"""Locate visible role elements before interpreting their lettering or images."""
from __future__ import annotations

import re
from collections.abc import Callable, Iterator

from app.services.site_import.look_css import LookStyles
from app.services.site_import.squarespace.fidelity_structure import Node, Structure

_BRAND = re.compile(r"(?:^|[-_])(?:logo|site[-_]?title|site[-_]?name|header[-_]title)(?:$|[-_])", re.IGNORECASE)
_NAV = re.compile(r"(?:^|[-_])(?:nav|navigation)(?:$|[-_])", re.IGNORECASE)
_CONTENT = re.compile(r"(?:^|[-_])(?:product|gallery|banner|image[-_]?block|block[-_]image)(?:$|[-_])", re.IGNORECASE)
_HEADINGS = {f"h{i}" for i in range(1, 7)}
_PAGE_WRAPPER = re.compile(r"^(?:site[-_]?wrapper|page[-_]?wrapper|site[-_]?container|canvas)$", re.IGNORECASE)


def _named(node, pattern):
    return any(pattern.search(token) for token in [node.attrs.get("id", ""), *node.attrs.get("class", "").split()])


def _nav(node):
    return node.tag == "nav" or node.attrs.get("role") == "navigation" or _named(node, _NAV)


def _content(node):
    return node.tag in {"main", "article", "footer", "aside"} or _named(node, _CONTENT)


class LookPage:
    def __init__(self, home: str, css: LookStyles):
        tree = Structure(home)
        self.page_title: str | None = None
        self.nodes: list[Node] = []
        self.styles: dict[int, dict[str, str]] = {}
        self.parents: dict[int, Node] = {}

        def visit(node, lineage, parent_style, variables):
            if node.tag == "title" and (not lineage or lineage[-1] & {"html", "head"}):
                self.page_title = self.page_title or node.words().strip() or None
            if node.tag in {"title", "template", "script", "style", "noscript"} or "hidden" in node.attrs:
                return
            if len(lineage) >= 128:
                raise ValueError("Old page nesting too deep to read the visible look reliably")
            lineage = [*lineage, css.tokens(node)]
            if node.tag == "head":
                for child in node.nodes():
                    if child.tag == "title":
                        visit(child, lineage, {}, {})
                return
            style, variables = css.compute(node, lineage, parent_style, variables)
            if style.get("display") == "none" or style.get("visibility") in {"hidden", "collapse"}:
                return
            self.nodes.append(node)
            self.styles[id(node)] = style
            for child in node.nodes():
                self.parents[id(child)] = node
                visit(child, lineage, style, variables)

        for node in tree.root.nodes():
            visit(node, [], {}, {})

    def ancestors(self, node):
        while node is not None:
            yield node
            node = self.parents.get(id(node))

    def walk(self, node: Node, exclude: Callable[[Node], bool] = lambda _: False) -> Iterator[Node]:
        if id(node) in self.styles and not exclude(node):
            yield node
            for child in node.nodes():
                yield from self.walk(child, exclude)

    def style(self, node):
        return self.styles.get(id(node), {})

    def header(self):
        # A navigation landmark nested in content/footer is not the site's masthead.
        def in_masthead(node):
            return not any(_content(n) for n in self.ancestors(node) if n.tag not in {"html", "body"})

        for node in self.nodes:
            if node.tag in {"html", "body"} or _named(node, _PAGE_WRAPPER):
                continue
            landmark = node.tag == "header" or node.attrs.get("id") == "header"
            if landmark and in_masthead(node) and not any(n.tag == "main" for n in self.walk(node)):
                return node
        # Older templates have no landmark. Accept the smallest shared container
        # only if its visible words and images belong to branding or navigation.
        checked = set()
        for nav in self.nodes:
            if not _nav(nav) or not in_masthead(nav):
                continue
            for box in self.ancestors(nav):
                if box.tag in {"html", "body"} or _named(box, _PAGE_WRAPPER):
                    break
                if id(box) in checked:
                    continue
                checked.add(id(box))
                nodes = list(self.walk(box))
                if any(_content(n) for n in nodes):
                    break
                if not any(n is not box and _named(n, _BRAND) for n in nodes):
                    continue
                outside = self.walk(box, lambda n, box=box: n is not box and (_nav(n) or _named(n, _BRAND)))
                if not any(n.tag == "img" or _own_words(n) for n in outside):
                    return box
        return None

    def branding(self, header):
        nodes = list(self.walk(header, _content)) if header else []
        brands = [n for n in nodes if n.tag not in {"html", "body"} and _named(n, _BRAND)]
        brand_ids = {id(n) for n in brands}

        def branded(node):
            for a in self.ancestors(node):
                if id(a) in brand_ids:
                    return True
                if _nav(a):
                    break
            return False

        inside = [n for n in nodes if branded(n)]
        # Nested #logo > h1.logo is one title, not two competing readings.
        words = [n for n in inside if _own_words(n)]
        owners = {id(next(a for a in self.ancestors(n) if id(a) in brand_ids)) for n in words}
        outer = {id(a) for n in brands if id(n) in owners for a in self.ancestors(self.parents.get(id(n)))}
        innermost = owners - outer
        title = next((n for n in brands if id(n) in innermost), None)
        title_words = [n for n in words if any(a is title for a in self.ancestors(n))]
        image = next((n for n in inside if n.tag == "img" and (n.attrs.get("data-src") or n.attrs.get("src"))), None)
        return title, title_words, image

    def title_text(self, title):
        transforms = set()

        def text(node):
            if id(node) not in self.styles or _content(node) or (node is not title and _nav(node)):
                return ""
            transform = self.style(node).get("text-transform")
            pieces = []
            for part in node.children:
                if isinstance(part, Node):
                    pieces.append(" " if part.tag == "br" else text(part))
                else:
                    if part.strip() and transform in {"uppercase", "lowercase", "capitalize"}:
                        transforms.add(transform)
                        part = part.upper() if transform == "uppercase" else part.lower() if transform == "lowercase" else part.title()
                    pieces.append(part)
            return "".join(pieces)

        return " ".join(text(title).split()), transforms

    def role_nodes(self, header, brand_words):
        header_ids = {id(n) for n in self.walk(header)} if header else set()
        paragraphs, prose, headings = [], [], []
        for n in self.nodes:
            if id(n) in header_ids or not _own_words(n):
                continue
            ancestors = list(self.ancestors(n))
            if any(_nav(a) or a.tag in {"header", "footer"} for a in ancestors):
                continue
            if any(a.tag in _HEADINGS for a in ancestors):
                headings.append(n)
            elif any(a.tag == "p" for a in ancestors):
                paragraphs.append(n)
            else:
                prose.append(n)
        body = next((n for n in self.nodes if n.tag == "body"), None)
        menus = [n for n in self.walk(header, _content) if _nav(n)] if header else []
        nav = next((n for n in menus if n.tag == "nav"), next(iter(menus), None))
        brand_ids = {id(n) for n in brand_words}
        menu_words = [n for n in self.walk(nav) if _own_words(n) and id(n) not in brand_ids] if nav else []
        links = [n for n in menu_words if any(a.tag == "a" for a in self.ancestors(n))]
        return {"primary": paragraphs or prose or ([body] if body else []), "heading": headings,
                "brand": brand_words, "nav": links or menu_words}, nav


def _own_words(node):
    return any(isinstance(child, str) and child.strip() for child in node.children)
