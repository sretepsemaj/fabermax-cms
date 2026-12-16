"""An organizer's outline of the new site, turned into pages: the old site's content, arranged.

The outline (orion/workflows/import-organizer.md) names the pages, each
made of templates and looks, and fills their slots by reference to the
source catalog (sources.py): "t12" for a paragraph, "i3" for a photo, "d2"
for a document, "c1" for a category's cover. Code puts the real content in
and checks every page and section as the admin would before anything is
written. An outline that cannot be used is refused with the reason, so the
organizer can be asked once more.

The collection, its categories and the gallery pages are made by code
(onto_starter.build_collection_spec); the outline places them in the menu
and links to them.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.html import compile_layout
from app.cms.starters import SiteStarter
from app.schemas.media_vocabulary import MediaRole
from app.schemas.site_import import ImportPlan
from app.services.site_import.apply.lists import fold_lists
from app.services.site_import.apply.mapping import gallery_page
from app.services.site_import.apply.onto_starter import (
    build_collection_spec,
    with_style_home,
)
from app.services.site_import.apply.outline_values import (
    OutlineContext,
    OutlineRefused,
    check_section,
    outline_values,
)
from app.services.site_import.apply.sources import SourceCatalog, source_catalog
from app.services.site_import.apply.specs import (
    ApplySpec,
    PageSpec,
)
from app.services.site_import.apply.style_pages import with_style_pages
from app.utils.slug import slugify

SECTIONS_SCHEMA = "page.sections.v1"
MAX_SECTIONS = 12
_MAX_PROBLEMS = 12
_PATH = re.compile(r"/|(/[a-z0-9]+(?:-[a-z0-9]+)*)+")
_TEMPLATES = {"home": "home", "content": "content", "contact": "contact"}
_ROLES: dict[str, MediaRole] = {"home": "home_image", "content": "content_image", "contact": "contact_image"}


@dataclass
class CollectionTarget:
    """The collection the import fills, made by code, that the outline places and links to."""
    key: str
    label: str
    galleries_as_series: bool = False


def build_outlined_spec(
    plan: ImportPlan, answer: dict[str, Any], starter: SiteStarter, target: CollectionTarget, *, site_name: str = "",
) -> ApplySpec:
    """The pages the outline describes, with the collection's pages made by code.

    Under a Style whose home is photos only (Gallery & Jeweler, Gallery flow), the
    Style's photos open the home and the outline's home keeps only its story and
    invitation sections (onto_starter.with_style_home).
    """
    spec, categories = build_collection_spec(
        plan, starter, collection=target.key, collection_label=target.label, galleries_as_series=target.galleries_as_series,
    )
    if not target.galleries_as_series:
        spec.pages.extend(gallery_page(page, spec, 0) for page in plan.pages if page.kind == "gallery")
    fixed = {page.path for page in spec.pages}
    catalog = source_catalog(plan)
    pages = _list(answer, "pages")
    paths = [str(page.get("path") or "") for page in pages]
    _check_paths(paths, fixed)
    _check_coverage(answer, pages, catalog)
    context = OutlineContext(
        catalog=catalog, spec=spec, paths=set(paths) | fixed,
        covers={f"c{number}": key for number, (_, key) in enumerate(categories, start=1) if key},
        collection=target.key, categories={page.path.rsplit("/", 1)[-1] for page, _ in categories},
    )
    problems: list[str] = []
    made = [_page(page, context, problems) for page in pages]
    unused = sorted(set(catalog.documents) - context.used_documents, key=lambda key: int(key[1:]))
    if unused:
        problems.append(f"every document must be linked from a page; these are not: {', '.join(unused)}")
    if problems:
        # All of them at once, so a second attempt can fix them all.
        raise OutlineRefused("; ".join(problems[:_MAX_PROBLEMS]))
    menu = [str(path) for path in _list(answer, "menu")]
    if categories:
        # The work comes first in a maker's menu, whatever order the outline gave.
        root = f"/{target.key}"
        menu = [root, *(path for path in menu if path != root)]
    _place_in_menu(menu, made, spec)
    spec.pages = [*made[:1], *spec.pages, *made[1:]] if made and made[0].path == "/" else [*spec.pages, *made]
    if spec.pages[0].path == "/":
        with_style_home(spec.pages[0], starter, spec, target.key, categories, site_name)
    with_style_pages(spec, starter, [page.path.rsplit("/", 1)[-1] for page, _ in categories])
    spec.notes.extend(_unused_notes(context))
    notes = str(answer.get("notes") or "").strip()
    if notes:
        spec.notes.append(f"Orion: {notes}")
    return spec


def _list(answer: dict[str, Any], name: str) -> list[Any]:
    value = answer.get(name)
    if not isinstance(value, list):
        raise OutlineRefused(f"{name} must be a list")
    return value


def _check_paths(paths: list[str], fixed: set[str]) -> None:
    bad = [path for path in paths if not _PATH.fullmatch(path)]
    if bad:
        raise OutlineRefused(f"a page path is / or lowercase words joined by hyphens, such as /about; not {', '.join(bad)}")
    twice = sorted({path for path in paths if paths.count(path) > 1})
    if twice:
        raise OutlineRefused(f"each page needs its own path; used twice: {', '.join(twice)}")
    taken = sorted(set(paths) & fixed)
    if taken:
        raise OutlineRefused(f"these paths belong to the collection's pages, made by code: {', '.join(taken)}")
    if "/" not in paths:
        raise OutlineRefused("the outline needs a home page at /")


def _check_coverage(answer: dict[str, Any], pages: list[dict[str, Any]], catalog: SourceCatalog) -> None:
    """Every old page goes somewhere, or is dropped with a reason: nothing is lost unnoticed."""
    known = {page.path for page in catalog.pages}
    used = {str(path) for page in pages for path in page.get("from_pages") or []}
    dropped = {str(item.get("path")) for item in _list(answer, "dropped") if isinstance(item, dict)}
    strange = sorted((used | dropped) - known)
    if strange:
        raise OutlineRefused(f"from_pages and dropped name old pages from source_pages only; not {', '.join(strange)}")
    missing = sorted(known - used - dropped)
    if missing:
        raise OutlineRefused(f"these old pages are in no page's from_pages and not dropped: {', '.join(missing)}")


def _page(page: dict[str, Any], context: OutlineContext, problems: list[str]) -> PageSpec:
    """The page, with each section that cannot be used left out and its problem added to `problems`."""
    path, title = str(page["path"]), str(page.get("title") or "").strip()
    kind = "home" if path == "/" else str(page.get("kind") or "content")
    if kind not in _TEMPLATES or (kind == "home") != (path == "/"):
        raise OutlineRefused(f"{path}: kind is home for / only, and content or contact for every other page")
    if not title or len(title) > 120:
        raise OutlineRefused(f"{path}: a page needs a title of at most 120 characters")
    sections = page.get("sections")
    if not isinstance(sections, list) or not 1 <= len(sections) <= MAX_SECTIONS:
        raise OutlineRefused(f"{path}: a page has between 1 and {MAX_SECTIONS} sections")
    context.role, context.title = _ROLES[kind], title
    slug = slugify(title if path == "/" else path, fallback="page").replace("-", "_")[:40]
    made = []
    for number, section in enumerate(sections, start=1):
        try:
            made.append(_section(section, context, f"{path} section {number}", f"org_{slug}_{number}"))
        except OutlineRefused as exc:
            problems.append(str(exc))
    made = fold_lists(made)
    label = str(page.get("menu_label") or "").strip()[:60] or title
    return PageSpec(title=title, path=path, template=_TEMPLATES[kind], nav_label=None if path == "/" else label,
                    nav_order=None, show_in_nav=False, content={"schema": SECTIONS_SCHEMA, "sections": made})


def _section(section: Any, context: OutlineContext, where: str, section_id: str) -> dict[str, Any]:
    if not isinstance(section, dict):
        raise OutlineRefused(f"{where}: a section is an object with template, variant and values_json")
    template = str(section.get("template") or "")
    layout = BUILTIN_LAYOUTS.get(f"slot_section.{template}")
    if layout is None:
        known = ", ".join(key.removeprefix("slot_section.") for key in BUILTIN_LAYOUTS)
        raise OutlineRefused(f"{where}: there is no template {template!r}; use one of {known}")
    variant = str(section.get("variant") or "")
    if variant not in {item.key for item in layout.variants}:
        looks = ", ".join(item.key for item in layout.variants)
        raise OutlineRefused(f"{where}: {template} has no look {variant!r}; use one of {looks}")
    try:
        values = json.loads(str(section.get("values_json") or "{}"))
    except json.JSONDecodeError as exc:
        raise OutlineRefused(f"{where}: values_json is not valid JSON: {exc}") from exc
    if not isinstance(values, dict):
        raise OutlineRefused(f"{where}: values_json is an object keyed by slot name")
    resolved = outline_values(values, compile_layout(layout.source).slots, context, f"{where} ({template})")
    check_section(section_id, layout, variant, resolved, f"{where} ({template})")
    return {"id": section_id, "type": "slot_section", "layout": layout.key,
            "settings": {"variant": variant}, "content": {"values": resolved}}


def _place_in_menu(menu: list[Any], made: list[PageSpec], spec: ApplySpec) -> None:
    """The menu's top level, in the outline's order; pages left out of it are reached by links."""
    pages = {page.path: page for page in [*made, *spec.pages]}
    grouped = set(spec.menu_group.paths) if spec.menu_group else set()
    strange = [str(path) for path in menu if path not in pages or path == "/" or path in grouped]
    if strange:
        raise OutlineRefused(f"the menu lists pages of the outline or the collection, without / or its categories; not {', '.join(strange)}")
    for page in pages.values():
        if page.path not in grouped:
            page.show_in_nav, page.nav_order = False, None
    for order, path in enumerate(menu, start=1):
        page = pages[str(path)]
        page.show_in_nav, page.nav_order = True, order
        page.nav_label = page.nav_label or page.title


def _unused_notes(context: OutlineContext) -> list[str]:
    """The old site's words and photos that went nowhere, page by page, for the review."""
    notes = []
    for page in context.catalog.pages:
        lines = [text for text in context.catalog.texts.values() if text.page == page.path and text.id not in context.used_texts]
        if lines:
            first = lines[0].text if len(lines[0].text) <= 60 else lines[0].text[:57] + "..."
            notes.append(f"{page.path}: {len(lines)} line{'s' if len(lines) > 1 else ''} of the old page not used, such as {first!r}.")
    used_images = {media.key for media in context.spec.media}
    left = [image for image in context.catalog.images.values() if f"img-{image.id}" not in used_images]
    if left:
        notes.append(f"{len(left)} photo{'s' if len(left) > 1 else ''} from the old pages not used.")
    return notes
