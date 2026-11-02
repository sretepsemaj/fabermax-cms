from __future__ import annotations

from copy import deepcopy

from app.cms.slot_layouts.headings import heading_tree
from app.cms.slot_layouts.html import compile_layout

SOURCE = '''<section><h2 data-slot="title" data-kind="text"></h2>
<ul data-slot="cards" data-kind="list"><li><h2 data-slot="title" data-kind="text"></h2></li></ul></section>'''


def test_heading_level_changes_only_the_non_repeated_title() -> None:
    tree = heading_tree(compile_layout(SOURCE).tree, "h1")
    children = tree[0]["children"]
    assert children[0]["tag"] == "h1"
    assert children[1]["children"][0]["children"][0]["tag"] == "h2"


def test_heading_level_does_not_mutate_cached_template_tree() -> None:
    original = compile_layout(SOURCE).tree
    before = deepcopy(original)
    heading_tree(original, "h1")
    assert original == before


def test_unknown_stored_heading_level_keeps_the_original_tree() -> None:
    tree = compile_layout(SOURCE).tree
    assert heading_tree(tree, "h9") == tree
