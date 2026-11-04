"""The scene sheet: every scene of a site on a phone, a tablet and a laptop, on one page.

Usage, from the repository root (development only; the browser is a dev tool):
  .venv/bin/python backend/app/utils/scripts/scene_sheet.py --site mary-flow

Builds the site as it is published, takes a picture of each scene where it
holds still (motion on), and writes one page, sheet.html, with a row per
scene and the three screens side by side, into
<data>/screenshots/scene-sheet/<site>/<date-time>/. The page holds its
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

from app.core.config import DATA_DIR  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402
from app.services.template_check.scenes import scene_pages_db, shoot_scenes  # noqa: E402
from app.services.template_check.sheet import sheet_html  # noqa: E402
from app.services.template_check.shoot import build_site_db  # noqa: E402

SHEETS = DATA_DIR / "screenshots" / "scene-sheet"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Every scene of a site on a phone, a tablet and a laptop, on one page.")
    parser.add_argument("--site", required=True, help="The site, by slug.")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site)).scalar_one_or_none()
        if site is None:
            print(f"No site called {args.site!r}.", file=sys.stderr)
            return 1
        taken = datetime.now()
        out = SHEETS / site.slug / taken.strftime("%Y%m%d-%H%M%S")
        with use_site(site.id):
            print(f"Building {site.slug} as it is published...", flush=True)
            folder = build_site_db(db)
            pages = scene_pages_db(db, folder)
            count = sum(len(page.scenes) for page in pages)
            print(f"Pictures of {count} scenes on {len(pages)} pages, on 3 screens...", flush=True)
            shots = shoot_scenes(folder, pages, out)
        titles = {page.path: page.title for page in pages}
        sheet = out / "sheet.html"
        sheet.write_text(sheet_html(site.name, taken.strftime("%Y-%m-%d %H:%M"), shots, titles), encoding="utf-8")
    print(f"Scene sheet: {sheet}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
