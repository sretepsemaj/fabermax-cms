"""Keep a site's old links working, from an import it already had.

New imports record their redirects themselves (import_squarespace.py). For a
site imported before that, this reads the plan the import saved and lists
each old address with its page now.

Usage, from the repository root (or ops/live.sh import_redirects.py ... on live):
  .venv/bin/python backend/app/utils/scripts/import_redirects.py --site joyce-robins --plan <plan.json>
  .venv/bin/python backend/app/utils/scripts/import_redirects.py --site joyce-robins --plan <plan.json> --apply

Without --apply nothing is saved: it prints what it would keep. Saving again
updates the same old addresses; nothing else on the site changes.
"""
from __future__ import annotations

import argparse
import json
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
from app.schemas.site_import import ImportPlan  # noqa: E402
from app.services.redirects.commands import save_redirects  # noqa: E402
from app.services.redirects.from_import import redirects_from_plan  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Keep a site's old links working, from a saved import plan.")
    parser.add_argument("--site", required=True, help="The site (its slug).")
    parser.add_argument("--plan", required=True, type=Path, help="The plan.json an import saved.")
    parser.add_argument("--apply", action="store_true", help="Save the redirects.")
    args = parser.parse_args(argv)
    try:
        plan = ImportPlan.model_validate(json.loads(args.plan.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print(f"Could not read the plan {args.plan}: {exc}", file=sys.stderr)
        return 2
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site)).scalar_one_or_none()
        if site is None:
            print(f"No site with the slug {args.site!r}", file=sys.stderr)
            return 2
        with use_site(site.id):
            redirects = redirects_from_plan(db, plan)
            for old, new in sorted(redirects.items()):
                print(f"{old} -> {new}")
            if not args.apply:
                print(f"\n{len(redirects)} old addresses would lead to their new pages. Add --apply to save them.")
                return 0
            print(f"\nSaved: {save_redirects(db, redirects)} old addresses now lead to their new pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
