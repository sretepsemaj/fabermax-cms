"""The scene sheet: every scene of a site on a phone, a tablet and a laptop, on one page.

Usage, from the repository root (development only; the browser is a dev tool):
  .venv/bin/python backend/app/utils/scripts/scene_sheet.py --site mary-flow
  .venv/bin/python backend/app/utils/scripts/scene_sheet.py --site mary-flow --catalog

--catalog makes the scene catalog instead: every kind of scene (each
template in its first look) filled with the site's own photos and words
samples, with a box to tick on each, to choose the scenes every Style is
built from. It adds a page for the pictures and removes it after.

Builds the site as it is published, takes a picture of each scene where it
holds still (motion on), and writes one page, sheet.html, with a row per
scene and the three screens side by side, into
<data>/screenshots/scene-sheet/<site>/<date-time>/, with the skin's sign-off
checklist measured first (services/template_check/signoff.py). The page holds its
pictures, so it can be opened or shared as it is.

Needs Playwright's browser once: make screenshots-setup.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from sqlalchemy import select

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS  # noqa: E402
from app.core.config import DATA_DIR  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import CmsPage, Site  # noqa: E402
from app.services.cms_pages.commands import delete_admin_page_db  # noqa: E402
from app.services.cms_pages.template_gallery import write_template_gallery_db  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402
from app.services.template_check.scenes import scene_pages_db, shoot_scenes  # noqa: E402
from app.services.template_check.sheet import sheet_html  # noqa: E402
from app.services.template_check.shoot import build_site_db  # noqa: E402
from app.services.template_check.signoff import check_signoff, picture_sizes_note  # noqa: E402

SHEETS = DATA_DIR / "screenshots" / "scene-sheet"
CATALOG_PATH = "/scene-catalog"


def _catalog_notes() -> dict[str, str]:
    """Under each scene: what it is for and how many looks it has."""
    notes = {}
    for layout in BUILTIN_LAYOUTS.values():
        label = f"{layout.label} · {layout.variants[0].label}" if layout.variants else layout.label
        others = len(layout.variants) - 1
        notes[label] = layout.description + (f" ({others} more look{'s' if others != 1 else ''}.)" if others else "")
    return notes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Every scene of a site on a phone, a tablet and a laptop, on one page.")
    parser.add_argument("--site", required=True, help="The site, by slug.")
    parser.add_argument("--catalog", action="store_true", help="Every kind of scene once, with a box to tick, instead of the site's pages.")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site)).scalar_one_or_none()
        if site is None:
            print(f"No site called {args.site!r}.", file=sys.stderr)
            return 1
        taken = datetime.now()
        out = SHEETS / site.slug / (taken.strftime("%Y%m%d-%H%M%S") + ("-catalog" if args.catalog else ""))
        with use_site(site.id):
            if args.catalog:
                write_template_gallery_db(db, path=CATALOG_PATH, first_looks=True, title="Scene catalog")
            try:
                print(f"Building {site.slug} as it is published...", flush=True)
                folder = build_site_db(db)
                pages = scene_pages_db(db, folder, only=CATALOG_PATH if args.catalog else None)
                count = sum(len(page.scenes) for page in pages)
                print(f"Pictures of {count} scenes on {len(pages)} pages, on 3 screens...", flush=True)
                shots = shoot_scenes(folder, pages, out)
                signoff = None
                if not args.catalog:
                    print("The sign-off checklist, on 5 screens...", flush=True)
                    signoff = check_signoff(folder, pages)
                    signoff.fields.append(picture_sizes_note(db))
            finally:
                if args.catalog:
                    page = db.execute(select(CmsPage).where(CmsPage.site_id == site.id, CmsPage.path == CATALOG_PATH)).scalar_one_or_none()
                    if page is not None:
                        delete_admin_page_db(db, page)
        titles = {page.path: page.title for page in pages}
        sheet = out / "sheet.html"
        name = f"{site.name}: scene catalog" if args.catalog else site.name
        page_html = sheet_html(name, taken.strftime("%Y-%m-%d %H:%M"), shots, titles,
                               picks=args.catalog, notes=_catalog_notes() if args.catalog else None, signoff=signoff)
        sheet.write_text(page_html, encoding="utf-8")
    print(f"Scene sheet: {sheet}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
