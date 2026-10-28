"""Read a Squarespace site and show what importing it would bring over.

    ops/live.sh import_squarespace.py --site joyce-robins --from https://joycerobins.com

Reads only public pages, as a visitor would, and writes nothing to the site:
the raw pages and the plan go to imports/sites/<site>/<run>/ in the data
folder, and a summary is printed. Applying the plan comes in a later step.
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
from app.services.site_import.fetch import HttpFetcher, ImportFetchError  # noqa: E402
from app.services.site_import.preview import preview_lines  # noqa: E402
from app.services.site_import.squarespace.reader import read_squarespace_site  # noqa: E402
from app.services.site_import.workspace import (  # noqa: E402
    import_workspace,
    make_import_run_id,
    save_plan,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preview importing a Squarespace site into a FaberMax site.")
    parser.add_argument("--site", required=True, help="The FaberMax site to import into (its slug).")
    parser.add_argument("--from", dest="source", required=True, help="The Squarespace site's address.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site.strip().lower())).scalar_one_or_none()
        if site is None:
            print(f"No site with the slug {args.site!r}", file=sys.stderr)
            return 1
        public_id = site.public_id
    workspace = import_workspace(public_id, make_import_run_id())
    try:
        plan = read_squarespace_site(args.source, HttpFetcher(workspace / "raw"))
    except (ImportFetchError, ValueError) as exc:
        print(f"Could not read {args.source}: {exc}", file=sys.stderr)
        return 1
    plan_path = save_plan(workspace, plan)
    print("\n".join(preview_lines(plan)))
    print(f"\nPlan saved to {plan_path}")
    print("Nothing was changed on the site.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
