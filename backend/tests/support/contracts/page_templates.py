from __future__ import annotations

from typing import Any

TEMPLATE_KEYS = {"value", "label", "description", "structured_fields"}
FIELD_KEYS = {
    "name",
    "label",
    "input",
    "description",
    "default",
    "placeholder",
    "rows",
    "options",
    "ui",
}
OPTION_KEYS = {"value", "label", "ui"}
FIELD_INPUTS = {"text", "textarea", "email", "select"}

TEMPLATE_VALUES = {"home", "contact", "content", "media", "custom"}
SECTION_TEMPLATES = {"home", "contact", "content"}

PAGE_SECTIONS_SCHEMA = "page.sections.v1"
SECTION_KEYS = {"id", "type", "layout", "content"}
# Section types each section template starts with, in order.
DEFAULT_SECTION_TYPES = {
    "home": ["hero"],
    "contact": ["contact_intro", "contact_details", "contact_form_block"],
    "content": ["content_hero", "rich_text"],
}

MEDIA_CONTENT_KEYS = {"show_page_header", "page_header", "source", "display", "links"}
MEDIA_PAGE_HEADER_KEYS = {"eyebrow", "heading", "intro"}
MEDIA_SOURCE_KEYS = {"mode", "media_role", "collection"}
MEDIA_DISPLAY_STR_KEYS = {"layout_variant"}
MEDIA_DISPLAY_BOOL_KEYS = {
    "show_title",
    "show_description",
    "show_price",
    "show_collection",
    "show_materials",
}


def assert_page_template_contract(template: Any) -> None:
    """A page template as returned by the admin page-templates endpoints."""
    assert isinstance(template, dict), "template must be an object"
    assert set(template.keys()) == TEMPLATE_KEYS, (
        f"template keys mismatch: {set(template.keys())}"
    )
    assert isinstance(template["value"], str) and template["value"]
    assert isinstance(template["label"], str) and template["label"]
    assert template["description"] is None or isinstance(template["description"], str)
    assert isinstance(template["structured_fields"], list)
    for field in template["structured_fields"]:
        _assert_field_contract(field)


def _assert_field_contract(field: Any) -> None:
    assert isinstance(field, dict), "structured field must be an object"
    assert set(field.keys()) == FIELD_KEYS, f"field keys mismatch: {set(field)}"
    assert isinstance(field["name"], str) and field["name"]
    assert isinstance(field["label"], str) and field["label"]
    assert field["input"] in FIELD_INPUTS
    for key in ("description", "default", "placeholder", "ui"):
        assert field[key] is None or isinstance(field[key], str), key
    assert field["rows"] is None or isinstance(field["rows"], int)
    assert isinstance(field["options"], list)
    for option in field["options"]:
        assert isinstance(option, dict), "field option must be an object"
        assert set(option.keys()) == OPTION_KEYS, f"option keys: {set(option)}"
        assert isinstance(option["value"], str)
        assert isinstance(option["label"], str)
        assert option["ui"] is None or isinstance(option["ui"], str)


def assert_default_content_contract(template: str, content: Any) -> None:
    """The content a page gets when its template supplies the defaults."""
    assert isinstance(content, dict), "content must be an object"
    if template in SECTION_TEMPLATES:
        _assert_sections_content(template, content)
    elif template == "media":
        _assert_media_content(content)
    else:
        assert content == {}, f"{template} has no default content"


def _assert_sections_content(template: str, content: dict[str, Any]) -> None:
    assert set(content.keys()) == {"schema", "sections"}
    assert content["schema"] == PAGE_SECTIONS_SCHEMA
    sections = content["sections"]
    assert isinstance(sections, list)
    assert [s["type"] for s in sections] == DEFAULT_SECTION_TYPES[template]
    for section in sections:
        assert set(section.keys()) == SECTION_KEYS, f"section keys: {set(section)}"
        assert isinstance(section["id"], str) and section["id"]
        assert isinstance(section["layout"], str)
        assert section["layout"].startswith(f"{section['type']}.")
        assert isinstance(section["content"], dict)


def _assert_media_content(content: dict[str, Any]) -> None:
    assert set(content.keys()) == MEDIA_CONTENT_KEYS
    assert isinstance(content["show_page_header"], bool)

    header = content["page_header"]
    assert set(header.keys()) == MEDIA_PAGE_HEADER_KEYS
    assert all(isinstance(header[key], str) for key in MEDIA_PAGE_HEADER_KEYS)

    source = content["source"]
    assert set(source.keys()) == MEDIA_SOURCE_KEYS
    assert all(isinstance(source[key], str) for key in MEDIA_SOURCE_KEYS)

    display = content["display"]
    assert set(display.keys()) == MEDIA_DISPLAY_STR_KEYS | MEDIA_DISPLAY_BOOL_KEYS
    for key in MEDIA_DISPLAY_STR_KEYS:
        assert isinstance(display[key], str), key
    for key in MEDIA_DISPLAY_BOOL_KEYS:
        assert isinstance(display[key], bool), key

    assert isinstance(content["links"], list)
