"""Work out the redirects of an imported site: each old address, and its page now.

An import keeps the old site's addresses in its plan (source_url). After the
plan is applied, each one is matched to what it became: a page by its path or
title, a piece by its title tidied as the import tidied it (preferring the
category its old collection became, pieces of the same name in order), a collection by the category most of its pieces landed in. What has
no match is left out; the published site sends unknown addresses home.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.schemas.site_import import ImportPlan
from app.services.redirects.paths import site_path
from app.services.site_import.apply.titles import tidy_title
from app.services.sites.context import active_site_id


def redirects_from_plan(db: Session, plan: ImportPlan) -> dict[str, str]:
    """Old path -> new path, for the active site; only addresses that changed."""
    site_id = active_site_id(db)
    pages = db.execute(select(CmsPage.path, CmsPage.title).where(CmsPage.site_id == site_id)).all()
    page_paths = {path for path, _ in pages}
    page_by_title = {_key(title): path for path, title in pages if title}
    pieces: dict[str, list[Media]] = defaultdict(list)
    for piece in db.execute(
        select(Media).where(Media.site_id == site_id, Media.is_deleted.is_(False)).order_by(Media.id)
    ).scalars():
        if piece.collection and piece.category and piece.slug:
            pieces[_key(piece.title)].append(piece)

    redirects: dict[str, str] = {}
    used: set[int] = set()

    def add(old_url: str, new_path: str | None) -> None:
        old = site_path(old_url)
        if old and new_path and old != new_path and old not in redirects:
            redirects[old] = new_path

    for page in plan.pages:
        old = site_path(page.source_url)
        add(page.source_url, old if old in page_paths else page_by_title.get(_key(page.title)))

    for collection in plan.collections:
        hint = _category_hint(site_path(collection.source_url) or collection.title)
        landed: Counter[tuple[str, str]] = Counter()
        for product in collection.products:
            # The import tidied the title the same way: its size moved out, a blank one is Untitled.
            name = tidy_title(product.title).title or "Untitled"
            choices = [piece for piece in pieces.get(_key(name), []) if piece.id not in used]
            if not choices:
                continue
            piece = min(choices, key=lambda candidate: candidate.category != hint)
            used.add(piece.id)
            landed[(piece.collection or "", piece.category or "")] += 1
            add(product.source_url, f"/{piece.collection}/{piece.category}/{piece.slug}")
        if landed:
            (name, category), _ = landed.most_common(1)[0]
            target = next((path for path in (f"/{name}/{category}", f"/{name}") if path in page_paths), None)
            add(collection.source_url, target)
        else:
            add(collection.source_url, page_by_title.get(_key(collection.title)))
    return redirects


def _key(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _category_hint(path_or_title: str) -> str:
    """ "/bracelets-1" is bracelets: Squarespace adds a number when a name is taken."""
    last = path_or_title.rstrip("/").rsplit("/", 1)[-1].lower()
    return re.sub(r"-\d+$", "", last)
