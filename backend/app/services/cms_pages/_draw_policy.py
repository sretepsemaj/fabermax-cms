"""Tenant-scoped Picture First writes, checked before any lossy compiler or mutation.

Grandfathering consumes exact violation occurrences, not a count budget. Section
positions are diagnostics, not identity. Compiler transport is deliberately excluded
from identity; schema/security validation is never bypassed by this policy.
"""
import json
import re
from collections import Counter
from copy import deepcopy
from itertools import chain
from typing import Any

from sqlalchemy.orm import Session

from app.cms.picture_first_draws import DRAWS
from app.models import CmsPage
from app.services.cms_pages.errors import CmsPageError
from app.services.sites.context import active_site_id


def _empty(value: Any) -> bool:
    if value is None or value == "":
        return True
    if isinstance(value, list):
        return all(_empty(item) for item in value)
    if isinstance(value, dict):
        defaults = DRAWS["transport"]["defaults"]
        return all(_empty(item) or (key in defaults and item == defaults[key]) for key, item in value.items())
    return False


def _site_path(value: Any) -> bool:
    return isinstance(value, str) and (value == "/" or bool(re.fullmatch(r"/(?:[A-Za-z0-9_~.\-]+/)*[A-Za-z0-9_~.\-]+/?", value))) and all(p not in {".", ".."} for p in value.split("/"))


def _fields(template: str, section: dict) -> dict | None:
    kind, layout = section.get("type"), section.get("layout")
    if not isinstance(kind, str) or not isinstance(layout, str):
        return None
    if template == "home":
        return DRAWS["write"]["home"].get(layout) if kind == "slot_section" else None
    if template not in {"content", "contact"}:
        return None
    if layout not in [f"{kind}.{key}" for key in DRAWS["rendering"]["layouts"].get(kind, [])]:
        return None
    fields = deepcopy(DRAWS["write"]["story"].get(layout if kind == "slot_section" else kind, {}))
    condition = DRAWS["write"]["conditions"]["picturedFields"].get(kind)
    values = section.get("content") or {}
    image = values.get(condition["image"]) if condition and isinstance(values, dict) else None
    if condition and not (isinstance(image, dict) and image.get("path")):
        for key in condition["fields"]:
            fields.pop(key, None)
    return fields


def _walk(value: Any, node: Any, path: str = "", defaults: Any = None):
    if node is True or _empty(value):
        return
    if node in ("image", "link", "siteLink"):
        if node == "siteLink" and isinstance(value, dict) and not _site_path(value.get("href")):
            yield path + ".href", value.get("href")
        defaults = DRAWS["transport"]["defaults"] if node == "image" else None
        node = DRAWS["transport"]["image" if node == "image" else "link"]
    if isinstance(node, list) and isinstance(value, list):
        for index, item in enumerate(value):
            yield from _walk(item, node[0], f"{path}[{index + 1}]")
    elif isinstance(node, dict) and isinstance(value, dict):
        for key, item in value.items():
            field = f"{path}.{key}" if path else key
            if key in node:
                yield from _walk(item, node[key], field)
            elif not _empty(item):
                default = defaults.get(key) if isinstance(defaults, dict) else None
                if isinstance(item, dict) and isinstance(default, dict):
                    yield from _walk(item, {}, field, default)
                elif not (isinstance(defaults, dict) and key in defaults and item == default):
                    yield field, item


def _identity(section: dict):
    return [section.get("id"), section.get("type"), section.get("layout")]


def _opaque(section: dict):
    content = section.get("content") or {}
    if section.get("type") == "slot_section" and isinstance(content, dict):
        transport = DRAWS["transport"]["slotContent"]
        content = {k: v for k, v in content.items() if k not in transport or (
            section.get("layout") in DRAWS["transport"]["opaqueSourceLayouts"]
            and k in DRAWS["transport"]["opaqueSourceFields"]
        )}
    raw_settings = section.get("settings") or {}
    settings = {k: v for k, v in raw_settings.items() if k not in DRAWS["transport"]["opaqueIgnoredSettings"]} if isinstance(raw_settings, dict) else raw_settings
    return {"content": content, "settings": settings}


def _violations(template: str, content: Any):
    if not isinstance(content, dict):
        return
    page_fields = DRAWS["write"]["pages"].get(template)
    if page_fields is None:
        return
    if template in {"content", "contact"}:
        # Page-level story setting; the schema checks its exact values. @clause DES-CNT-3
        page_fields = {**page_fields, "picture_split": True}
    for field, value in _walk(content, page_fields, defaults=DRAWS["write"]["mediaDefaults"] if template == "media" else None):
        yield [template], 0, field, value
    strips = 0
    links = 0
    sections = content.get("sections", [])
    if not isinstance(sections, list):
        return
    for position, section in enumerate(sections, 1):
        if not isinstance(section, dict):
            continue  # Existing schemas give malformed structures their normal error.
        fields = _fields(template, section)
        identity = _identity(section)
        values = section.get("content") or {}
        if section.get("type") == "slot_section":
            values = values.get("values", {}) if isinstance(values, dict) else {}
        if fields is None:
            yield identity, position, "layout " + str(section.get("layout")), _opaque(section)
        else:
            for field, value in _walk(values, fields):
                yield identity, position, field, value
        if template != "home" or not isinstance(values, dict):
            continue
        if section.get("layout") == "slot_section.gallery_strip" and isinstance(values.get("photos"), list) and values["photos"]:
            strips += 1
            if strips > DRAWS["write"]["conditions"]["home"]["maxPhotoStrips"]:
                yield identity, position, "photos (shadowed)", values["photos"]
            if len(values["photos"]) > DRAWS["write"]["conditions"]["home"]["maxPhotos"]:
                yield identity, position, "photos (at most twelve)", values["photos"]
        # Same precedence as legacy Home, including compatibility-only top-level links.
        for key, value in values.items():
            if isinstance(value, dict) and value.get("label") and _site_path(value.get("href")):
                links += 1
                if links > DRAWS["write"]["conditions"]["home"]["maxLinks"] and fields is not None and key == "action":
                    yield identity, position, key + " (shadowed)", True


def _home_choices(content: Any):
    """Enumerate populated sources, including the effective first occurrence."""
    sections = content.get("sections", []) if isinstance(content, dict) else []
    if not isinstance(sections, list):
        return
    for position, section in enumerate(sections, 1):
        if not isinstance(section, dict):
            continue
        values = section.get("content") or {}
        if section.get("type") == "slot_section" and isinstance(values, dict):
            values = values.get("values", {})
        if not isinstance(values, dict):
            continue
        if section.get("layout") == "slot_section.gallery_strip" and isinstance(values.get("photos"), list) and values["photos"]:
            yield "maxPhotoStrips", _identity(section), position, "photos"
        for field, value in values.items():
            if isinstance(value, dict) and value.get("label") and _site_path(value.get("href")):
                yield "maxLinks", _identity(section), position, field


def _new_home_choices(content: Any, stored: Any):
    """Beyond normal capacity, every choice must match a saved occurrence.

    The effective first choice must not get a free pass while a saved effective
    choice spends its reservation as a shadow. Match identities here; the normal
    violation pass still checks undrawn values and shadowed photo contents.
    """
    choices = list(_home_choices(content))
    counts = Counter(kind for kind, _, _, _ in choices)
    saved = Counter(_token(identity, field, kind) for kind, identity, _, field in _home_choices(stored))
    for kind, identity, position, field in choices:
        if counts[kind] <= DRAWS["write"]["conditions"]["home"][kind]:
            continue
        token = _token(identity, field, kind)
        if saved[token]:
            saved[token] -= 1
        else:
            yield identity, position, field + " (additional choice)", True


def _token(identity, field, value):
    return json.dumps([identity, field, value], sort_keys=True, separators=(",", ":"))


def words_only_home(content: Any) -> bool:
    """A Home with a words section (slot_section.text) is a words-only Home. @clause DES-HOM-4"""
    sections = content.get("sections") if isinstance(content, dict) else None
    return isinstance(sections, list) and any(
        isinstance(section, dict) and section.get("type") == "slot_section" and section.get("layout") == "slot_section.text"
        for section in sections)


def default_draw_content_db(db: Session, template: str, content: Any) -> Any:
    """Avoid injecting Classic starter sections on an empty Picture First write."""
    if content or template not in {"home", "content", "contact"}:
        return content
    return deepcopy(DRAWS["write"]["defaultSections"])


def check_draw_policy_db(db: Session, template: str, content: Any, *, page: CmsPage | None = None) -> None:
    """Check raw and effective input before mutation, without changing it."""
    site_id = active_site_id(db)
    if page is not None and page.site_id != site_id:
        raise CmsPageError(code="ADMIN_PAGE_NOT_FOUND", message="Page not found", status_code=404)
    if template == "home" and words_only_home(content):
        # DES-HOM-4: a Home with a words section is drawn as a story page, so it is checked as one.
        template = "content"
    sections = content.get("sections", []) if isinstance(content, dict) else []
    doors = [s for s in sections if isinstance(s, dict) and s.get("layout") == "slot_section.doorways"] if isinstance(sections, list) else []
    if doors and (template != "home" or len(doors) > 1):
        raise CmsPageError(code="ADMIN_PAGE_UNDRAWN_CONTENT", status_code=422,
                           message="Only Home may have Doorways, with at most one Doorways section.")
    previous = Counter(
        _token(identity, field, value)
        for identity, _, field, value in _violations(template, page.content_json if page and page.template == template else None)
        if not field.endswith(" (shadowed)")
    )
    # Existing Home choices reserve one occurrence regardless of order. A saved
    # CTA action remains an allowed part to edit (including Mary's legacy Home).
    # This does not permit another action/strip, or edits to undrawn CTA fields.
    stored_sections = (page.content_json or {}).get("sections", []) if page else []
    if page and page.template == template == "home" and isinstance(stored_sections, list):
        for section in stored_sections:
            if not isinstance(section, dict):
                continue
            section_content = section.get("content")
            values = section_content.get("values", {}) if isinstance(section_content, dict) else {}
            if not isinstance(values, dict):
                continue
            if section.get("layout") == "slot_section.gallery_strip" and values.get("photos"):
                previous[_token(_identity(section), "photos (shadowed)", values["photos"])] += 1
            if section.get("layout") == "slot_section.call_to_action" and not _empty(values.get("action")):
                previous[_token(_identity(section), "action (shadowed)", True)] += 1
    if template == "home" and isinstance(content, dict) and isinstance(content.get("sections"), list):
        first_strip = first_link = False
        for section in content["sections"]:
            if not isinstance(section, dict):
                continue
            section_content = section.get("content")
            values = section_content.get("values", {}) if isinstance(section_content, dict) else {}
            if not isinstance(values, dict):
                continue
            if section.get("layout") == "slot_section.gallery_strip" and values.get("photos") and not first_strip:
                first_strip = True
                token = _token(_identity(section), "photos (shadowed)", values["photos"])
                if previous[token]: previous[token] -= 1
            for key, value in values.items():
                if not first_link and isinstance(value, dict) and value.get("label") and _site_path(value.get("href")):
                    first_link = True
                    token = _token(_identity(section), key + " (shadowed)", True)
                    if previous[token]: previous[token] -= 1
    choice_violations = _new_home_choices(
        content, page.content_json if page and page.template == template else None,
    ) if template == "home" else ()
    # Keep the existing field/layout diagnostics ahead of the capacity check.
    for identity, position, field, value in chain(_violations(template, content), choice_violations):
        token = _token(identity, field, value)
        if previous[token]:
            previous[token] -= 1
            continue
        where = f"Section {position}" if position else "Page"
        raise CmsPageError(code="ADMIN_PAGE_UNDRAWN_CONTENT", status_code=422,
                           message=f"{where}: Picture First doesn't draw {field} on {template}.")
