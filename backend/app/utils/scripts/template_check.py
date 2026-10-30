"""The screenshot check: picture every template in every look, and compare with the approved pictures.

Usage, from the repository root (development only; the browser is a dev tool):
  .venv/bin/python backend/app/utils/scripts/template_check.py
  .venv/bin/python backend/app/utils/scripts/template_check.py --approve

Run it before merging any change to a template, a look, motion or the shared
styles (template-library.md, rule 4). It sets up its own site,
template-check, with made-up photos; for each of two themes far apart (calm
and bold) it builds the templates page twice, with short and with long
words, and pictures every section at phone and desktop width, motion off.
It also pictures the top of the home page of the development copies of real
sites (--sites). Pictures go to <data>/screenshots/template-check/runs/<time>/
and are compared with the approved ones: the summary line goes in the pull
request, report.html shows each change as before, after and the change in
red. Only what was meant to change may change.

--approve makes the latest run the approved pictures, after its change is
merged (or the first time).

Needs Playwright's browser once: make screenshots-setup.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    from app.utils.scripts._env import load_local_env

    load_local_env()

from sqlalchemy import select  # noqa: E402

from app.core.config import DATA_DIR  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site  # noqa: E402
from app.services.cms_pages.template_gallery import GALLERY_PATH  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402
from app.services.template_check.compare import compare, pictures  # noqa: E402
from app.services.template_check.shoot import (  # noqa: E402
    build_site_db,
    shoot_page_tops,
    shoot_sections,
)
from app.services.template_check.site import (  # noqa: E402
    LONG_PATH,
    THEMES,
    ensure_check_site_db,
    prepare_check_site_db,
)

CHECK_ROOT = DATA_DIR / "screenshots" / "template-check"
APPROVED = CHECK_ROOT / "approved"
RUNS = CHECK_ROOT / "runs"
REAL_SITES = ("mary-silverwood", "joyce-robins")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Picture every template in every look and compare with the approved pictures.")
    parser.add_argument("--sites", default=",".join(REAL_SITES),
                        help="Development sites whose home page is pictured too, by slug, comma-separated ('' for none).")
    parser.add_argument("--approve", action="store_true", help="Make the latest run the approved pictures; takes none.")
    return parser.parse_args(argv)


def latest_run() -> Path | None:
    runs = sorted(path for path in RUNS.glob("*") if path.is_dir()) if RUNS.is_dir() else []
    return runs[-1] if runs else None


def approve(run: Path) -> int:
    """Copies the run's pictures (not its diffs or report) to the approved folder, replacing it."""
    shutil.rmtree(APPROVED, ignore_errors=True)
    names = pictures(run)
    for name in names:
        target = APPROVED / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(run / name, target)
    return len(names)


def take_pictures(run: Path, sites: list[str]) -> None:
    init_db()
    with SessionLocal() as db:
        check_site = ensure_check_site_db(db)
        with use_site(check_site.id):
            for theme in THEMES:
                print(f"Pictures of every template, {theme} theme...", flush=True)
                prepare_check_site_db(db, theme)
                folder = build_site_db(db)
                shoot_sections(folder, {f"{GALLERY_PATH}/": f"{theme}/short", f"{LONG_PATH}/": f"{theme}/long"}, run)
        for slug in sites:
            site = db.execute(select(Site).where(Site.slug == slug)).scalar_one_or_none()
            if site is None:
                print(f"No site {slug!r} here; left out.")
                continue
            print(f"The top of {slug}'s home page...", flush=True)
            with use_site(site.id):
                shoot_page_tops(build_site_db(db), {"/": f"sites/{slug}"}, run)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.approve:
        run = latest_run()
        if run is None:
            print("No run to approve yet: run the check first.", file=sys.stderr)
            return 1
        print(f"Approved {approve(run)} pictures from {run.name}.")
        return 0
    run = RUNS / datetime.now().strftime("%Y%m%d-%H%M%S")
    take_pictures(run, [slug.strip() for slug in args.sites.split(",") if slug.strip()])
    if not APPROVED.is_dir():
        print(f"{len(pictures(run))} pictures in {run}. None are approved yet: look them over, then run with --approve.")
        return 0
    report = compare(run, APPROVED)
    print(report.summary())
    for name in report.changed:
        print(f"  changed: {name}")
    print(f"Report: {run / 'report.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
