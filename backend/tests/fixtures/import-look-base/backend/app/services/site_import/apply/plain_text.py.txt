"""Picture First prose and its sole inline syntax; never a rich-text dialect."""
from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any
from urllib.parse import urljoin, urlsplit

from app.services.redirects.import_identity import rewrite_links
from app.services.site_import.squarespace.fidelity_structure import Node, Structure

TOKEN = re.compile(r"\[([^\[\]]+)\]\(([^()\r\n]*)\)")
CANDIDATE = re.compile(r"\[[^\]]*\](?:\([^)\r\n]*\))?")
ADJACENT = re.compile(r"\[([^\[\]]+)\]\(([^()\r\n]*)\)([ \t]*)\[([^\[\]]+)\]\(\2\)")
MAILBOX = re.compile(r"mailto:[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", re.IGNORECASE)


def drawable(address: str) -> bool:
    if re.search(r"[\s\x00-\x1f\x7f\\]", address):
        return False
    if address == "/" or (re.fullmatch(r"/(?:[A-Za-z0-9_~.\-]+/)*[A-Za-z0-9_~.\-]+/?", address)
                          and not {".", ".."}.intersection(address.split("/"))):
        return True
    if re.match(r"https?://[^/]", address, re.IGNORECASE):
        try:
            url = urlsplit(address)
            # Reading port also rejects malformed/out-of-range authorities.
            _ = url.port
            return bool(url.hostname) and not url.username and not url.password
        except ValueError:
            return False
    return bool(MAILBOX.fullmatch(address) or re.fullmatch(r"tel:\+?\d[\d().-]*", address, re.IGNORECASE))


def map_tokens(value: str, convert: Callable[[str, str], str]) -> str:
    def replace(match: re.Match) -> str:
        token = TOKEN.fullmatch(match[0])
        return convert(token[1], token[2]) if token and drawable(token[2]) else match[0]
    return CANDIDATE.sub(replace, value)


def link_labels(value: str) -> str:
    return map_tokens(value, lambda label, address: label)


def plain_html(value: str, base: str, rejected: Callable[[str], None] = lambda address: None,
               omit_links: set[str] | None = None) -> str:
    """Decode once, flatten formatting, keep paragraph order and sentence anchors.

    Documents can be excluded here only when the caller retains their link-list entry.
    br is a space, matching the paragraph renderer's ordinary HTML whitespace.
    """
    paragraphs = {"p", "div", "section", "li", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6"}

    def walk(node: Node | str) -> str:
        if isinstance(node, str):
            return re.sub(r"\s+", " ", node)
        if node.tag in {"script", "style", "head", "template"}:
            return ""
        if node.tag == "br":
            return " "
        words = "".join(walk(child) for child in node.children)
        if node.tag == "a":
            address = node.attrs.get("href", "")
            if urljoin(base, address) in (omit_links or set()):
                return ""
            label = " ".join(words.replace("[", "").replace("]", "").split())
            # Relative old-site links are resolved before the reserved-identity pass.
            target = urljoin(base, address)
            # Spaces at a link's edges belong to the sentence, not the label.
            before = " " if words[:1].isspace() else ""
            after = " " if words[-1:].isspace() else ""
            if address and drawable(target) and not re.search(r"[()]", target) and label:
                return f"{before}[{label}]({target}){after}"
            rejected(address)
            return f"{before}{label}{after}"
        return f"\n\n{words}\n\n" if node.tag in paragraphs else words

    words = walk(Structure(value).root)
    # Builders often split one link into neighbours with the same address
    # (Squarespace: "Click " + "here to view ..."); keep it one link.
    while (joined := ADJACENT.sub(lambda m: f"[{m[1]}{m[3]}{m[4]}]({m[2]})", words)) != words:
        words = joined
    return "\n\n".join(" ".join(p.split()) for p in re.split(r"\n\s*\n", words) if p.strip())


def rewrite_inline(value: Any, base: str, targets: dict[str, str], rejected: Callable[[str, str], None],
                   part: str = "content", hosts: tuple[str, ...] | list[str] = ()) -> Any:
    """Adapt the identity service for inline tokens, after reserved slugs exist."""
    if isinstance(value, dict):
        return {k: rewrite_inline(v, base, targets, rejected, f"{part}.{k}", hosts) for k, v in value.items()}
    if isinstance(value, list):
        return [rewrite_inline(v, base, targets, rejected, f"{part}[{i}]", hosts) for i, v in enumerate(value, 1)]
    if isinstance(value, str):
        def replace(label: str, address: str) -> str:
            target = rewrite_links({"href": address}, base, targets, hosts)["href"]
            if drawable(target) and not re.search(r"[()]", target):
                return f"[{label}]({target})"
            rejected(address, part)
            return label
        return map_tokens(value, replace)
    return value
