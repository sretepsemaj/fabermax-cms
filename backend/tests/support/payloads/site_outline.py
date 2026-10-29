"""An import organizer's outline for the made-up shop (tests/support/helpers/site_import.py).

About and the press page become one page, home shows the work, and the
menu leads with the collection.
"""
from __future__ import annotations

import json
from typing import Any


def outline_section(template: str, variant: str, values: dict[str, Any]) -> dict[str, Any]:
    return {"template": template, "variant": variant, "values_json": json.dumps(values)}


OUTLINE: dict[str, Any] = {
    "summary": "A home page, the jewelry, About with the press, and Contact.",
    "pages": [
        {"path": "/", "title": "Home", "menu_label": "", "kind": "home", "from_pages": ["/"], "sections": [
            outline_section("hero", "beside", {"title": "Studio Example", "intro": {"text": ["t2"]},
                                               "photo": {"image": "i1", "alt": "A ring on a stone"},
                                               "action": {"label": "See the jewelry", "href": "/jewelry"}}),
            outline_section("collection_showcase", "large_first", {
                "title": "New work", "pieces": {"collection": "jewelry", "category": None, "limit": 6}}),
            outline_section("collections", "cards", {"title": "Collections", "collections": [
                {"link": {"label": "Rings", "href": "/jewelry/rings"}, "photo": {"image": "c1"}},
                {"link": {"label": "Bracelets", "href": "/jewelry/bracelets"}, "photo": {"image": "c2"}},
            ]}),
        ]},
        {"path": "/about", "title": "About", "menu_label": "About", "kind": "content",
         "from_pages": ["/about", "/selected-press"], "sections": [
            outline_section("text", "left", {"title": {"text": ["t4"]}, "body": {"text": ["t5"]}}),
            outline_section("link_list", "stacked", {"title": "Press", "links": [
                {"link": {"label": "Southwest Art, July 2008", "document": "d1"}},
                {"link": {"label": "The Pastel Journal, 2001", "document": "d2"}},
            ]}),
        ]},
        {"path": "/contact", "title": "Contact", "menu_label": "Contact", "kind": "contact", "from_pages": ["/contact"],
         "sections": [outline_section("contact_visit", "panel", {
             "title": "Contact", "intro": {"text": ["t6"]},
             "email": {"label": "hello@studio.example", "href": "mailto:hello@studio.example"}})]},
    ],
    "menu": ["/jewelry", "/about", "/contact"],
    "dropped": [],
    "notes": "",
}
