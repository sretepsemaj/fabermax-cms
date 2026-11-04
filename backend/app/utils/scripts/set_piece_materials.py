"""Name what a site's pieces are made of (their medium), many at once.

Usage, from the repository root (or ops/live.sh set_piece_materials.py ... on live):
  .venv/bin/python backend/app/utils/scripts/set_piece_materials.py --site mary-silverwood --category giclees --materials "Giclée print"
  .venv/bin/python backend/app/utils/scripts/set_piece_materials.py --site mary-silverwood --materials "Pastel" --apply

Without --apply nothing is written: it counts what would change. Only pieces
with no medium yet change (a medium set by hand stays), unless --overwrite.
Without --category, every piece of the site. Several materials: repeat
--materials. See services/media/materials.py.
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
from app.services.media.materials import set_piece_materials_db  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Name what a site's pieces are made of, many at once.")
    parser.add_argument("--site", required=True, help="The site, by slug.")
    parser.add_argument("--materials", action="append", required=True, help='The medium, as "Pastel"; repeat for more.')
    parser.add_argument("--category", default=None, help="Only this category's pieces (its address name, as giclees).")
    parser.add_argument("--overwrite", action="store_true", help="Also change pieces that already have a medium.")
    parser.add_argument("--apply", action="store_true", help="Write the change; without it nothing is written.")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site)).scalar_one_or_none()
        if site is None:
            print(f"No site called {args.site!r}.", file=sys.stderr)
            return 1
        with use_site(site.id):
            change = set_piece_materials_db(db, args.materials, category=args.category,
                                            overwrite=args.overwrite, apply=args.apply)
    which = f"{args.category} pieces" if args.category else "pieces"
    medium = ", ".join(args.materials)
    if args.apply:
        print(f"{change.changed} {which} now say {medium!r}; {change.kept} kept the medium they had.")
    else:
        print(f"{change.changed} {which} would say {medium!r}; {change.kept} keep the medium they have. "
              "Nothing was changed: add --apply.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
