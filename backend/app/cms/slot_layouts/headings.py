"""An opt-in page heading, without changing a reusable section's design.

Only the top-level title slot changes. Titles inside repeated cards/steps
remain section headings. Never mutate the cached compiled template tree.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any


def heading_tree(tree: list[dict[str, Any]], level: object) -> list[dict[str, Any]]:
    if level not in ("h1", "h2"):
        return tree
    result = deepcopy(tree)

    def change(nodes: list[dict[str, Any]]) -> bool:
        for node in nodes:
            slot = node.get("slot", {})
            if slot.get("kind") in {"list", "collection"}:
                continue
            if slot.get("name") == "title" and node.get("tag") in {"h1", "h2"}:
                node["tag"] = level
                return True
            if change(node.get("children", [])):
                return True
        return False

    change(result)
    return result
