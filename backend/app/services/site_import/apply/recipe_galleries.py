"""Resolve recipe collection filters into Picture First's structural indexes and category URLs."""
from dataclasses import replace

from app.services.site_import.apply.mapping import PRODUCT_CATEGORY, link_to
from app.services.site_import.apply.specs import ApplySpec, PageSpec
from app.utils.slug import slugify


def _entry(page: PageSpec, routes: dict[str, str]) -> PageSpec:
    """Keep the source address reachable when its galleries belong to a menu group."""
    links = [{"link": link_to(category.capitalize(), path)} for category, path in routes.items()]
    section = {"id": "collection_links", "type": "slot_section", "layout": "slot_section.link_list",
               "content": {"values": {"title": page.title, "links": links}}}
    return replace(page, template="content", show_in_nav=False,
                   content={"schema": "page.sections.v1", "sections": [section]})


def with_gallery_routes(
    spec: ApplySpec, existing: dict[str, tuple[str, list[str]] | None],
) -> tuple[ApplySpec, dict[str, list[str]]]:
    """Do not mutate the reviewed recipe or claim addresses reserved by other pages.

    Occupied paths are reserved unless the writer supplies a matching parent and
    import origin. Return the origins to record on the generated page rows.
    """
    group = spec.menu_group
    grouped_leaves: dict[str, list[str]] = {}
    reserved = {p.path for p in spec.pages}
    pages: list[PageSpec] = []
    media = list(spec.media)
    origins: dict[str, list[str]] = {}
    for page in spec.pages:
        collection = page.content.get("source", {}).get("collection") if page.template == "media" else None
        if not collection or (group and group.group_path and page.path in [group.group_path, *group.paths]):
            # Named starter groups already have a hub and addressed categories.
            pages.append(page)
            continue
        items = [(i, item) for i, item in enumerate(spec.media) if item.collection == collection]
        categories = dict.fromkeys(item.category or "photos" for _, item in items) or {PRODUCT_CATEGORY: None}
        if any(page.path == f"/{collection}/{category}" for category in categories):
            pages.append(page)
            continue
        grouped = group is not None and page.path in group.paths
        parent = f"/{slugify(group.label, fallback='group')}" if group and grouped else page.path
        routes: dict[str, str] = {}
        for category in categories:
            path = f"/{collection}/{category}"
            origin = [page.recipe_source_url, path]
            suffix = 2
            while path in reserved or (path in existing and existing[path] != (parent, origin)):
                path = f"/{collection}/{category}-{suffix}"
                suffix += 1
            reserved.add(path)
            routes[category] = path
            if page.recipe_source_url:
                origins[path] = origin
        for i, item in items:
            category = routes[item.category or "photos"].rsplit("/", 1)[-1]
            media[i] = replace(item, category=category, title=item.title or item.alt_text or page.title)
        if grouped:
            # A menu group cannot contain a second group. Put the actual leaf
            # galleries in the menu and link the source address to those leaves.
            grouped_leaves[page.path] = list(routes.values())
            pages.append(_entry(page, routes))
        else:
            pages.append(page)
        for category, path in routes.items():
            title = page.title if len(routes) == 1 else category.capitalize()
            pages.append(replace(page, path=path, title=title, nav_label=title, show_in_nav=grouped,
                                 parent_path=None if grouped else page.path))
    if group and grouped_leaves:
        group = replace(group, paths=[leaf for path in group.paths for leaf in grouped_leaves.get(path, [path])])
    return replace(spec, pages=pages, media=media, menu_group=group), origins
