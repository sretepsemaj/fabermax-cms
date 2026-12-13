"""Factual SEO drafts for the Picture First import, prepared without writes."""
from __future__ import annotations

from app.models import CmsPage
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.seo_words import prose, words


def cut(value: str, limit: int) -> str:
    result = ""
    for word in value.split():
        candidate = f"{result} {word}".strip()
        if len(candidate) > limit:
            break
        result = candidate
    return result.rstrip(" ,|-–—:;/")


def unique_title(value: str, parent: str, reserved: set[str]) -> str:
    title = cut(value, 60)
    number = 1
    while title in reserved:
        suffix = f" | {cut(parent, 30)}" if parent else ""
        if not parent or number > 1:
            suffix += f" | {number if parent else number + 1}"
        title = cut(value, 60 - len(suffix)) + suffix
        number += 1
    reserved.add(title)
    return title


def prepare_seo(spec: ApplySpec, site_name: str, existing: dict[str, CmsPage]) -> tuple[dict[str, dict[str, str]], dict[str, str], str]:
    """Reserve surviving titles first; aliases have already been mapped to one page."""
    name = words(site_name) or words(spec.source_site_title)
    paths = {page.path for page in spec.pages}
    reserved = {page.seo_title for path, page in existing.items() if path not in paths and page.seo_title}
    parents = {page.path: words(page.title) for page in spec.pages}
    old_title, old_description = prose(spec.source_site_title), prose(spec.source_site_description)
    defaults = {"title": cut(old_title or name, 60),
                "description": cut(old_description or next((words(p.source_prose) for p in spec.pages if words(p.source_prose)), name), 160)}
    result = {}
    retained_titles = retained_descriptions = 0
    for page in spec.pages:
        title, description = prose(page.source_seo_title), prose(page.source_seo_description)
        retained_titles += bool(title)
        retained_descriptions += bool(description)
        page_name = words(page.title)
        fallback_title = f"{page_name} | {name}"
        if page.path == "/":
            fallback_title = name + (f" | {old_description}" if old_description else "")
        title = cut(title, 60) or cut(fallback_title, 60) or cut(name, 60) or cut(page_name, 60)
        if not description:
            description = words(page.source_prose)
        if not description:
            if page.template == "media":
                count = f"{page.picture_count} " if page.picture_count else ""
                description = f"{page_name}: {count}pictures by {name}."
            else:
                description = f"{page_name}, {name}."
        description = cut(description, 160) or cut(f"{name}, {page_name}.", 160)
        if not title or not description or not all(defaults.values()):
            raise ValueError(f"{page.path}: no complete words fit the SEO limits")
        result[page.path] = {"seo_title": unique_title(title, parents.get(page.parent_path or "", ""), reserved),
                             "seo_description": description}
    summary = (f"SEO: {len(result)} pages prepared; retained {retained_titles} titles and "
               f"{retained_descriptions} descriptions from the old site; "
               f"{bool(old_title) + bool(old_description)} site defaults retained.")
    return result, defaults, summary
