"""Make the smaller sizes of pictures saved before sizes existed.

Pictures saved now get their sizes when saved, and an older picture gets them
the first time a page asks, so this is not required. Running it once after a
deploy makes the first visits fast.

Usage, from the repository root (or ops/live.sh make_picture_sizes.py ... on live):
  .venv/bin/python backend/app/utils/scripts/make_picture_sizes.py
  .venv/bin/python backend/app/utils/scripts/make_picture_sizes.py --site mary-flow --apply

Without --apply nothing is written: it counts what is missing.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy import select

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site  # noqa: E402
from app.services.media._storage import SITES_DIR_NAME, get_media_root, site_media_root  # noqa: E402
from app.services.media.images.sizes import ensure_sizes, main_files, missing_sizes  # noqa: E402


def _folder(site_slug: str | None) -> Path | None:
    if not site_slug:
        return get_media_root() / SITES_DIR_NAME
    init_db()
    with SessionLocal() as db:
        public_id = db.execute(select(Site.public_id).where(Site.slug == site_slug)).scalar_one_or_none()
    return site_media_root(public_id) if public_id else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Make the smaller sizes of older pictures.")
    parser.add_argument("--site", help="Only this site (its slug). Default: every site.")
    parser.add_argument("--apply", action="store_true", help="Write the sizes. Without it, only count.")
    args = parser.parse_args(argv)

    folder = _folder(args.site)
    if folder is None:
        print(f"No site called {args.site!r}.")
        return 1
    if not folder.is_dir():
        print("No pictures yet.")
        return 0

    pictures = main_files(folder)
    missing = [path for path in pictures if missing_sizes(path)]
    print(f"{len(pictures)} pictures, {len(missing)} without all their sizes.")
    if not args.apply:
        if missing:
            print("Run again with --apply to make them.")
        return 0

    made = 0
    for number, path in enumerate(missing, start=1):
        try:
            made += ensure_sizes(path)
        except (OSError, ValueError) as exc:  # one unreadable picture must not stop the rest
            print(f"  skipped {path.name}: {exc}")
        if number % 100 == 0:
            print(f"  {number} of {len(missing)} pictures done")
    print(f"Made {made} sizes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
