"""Put a site starter's pages on a site, with sample words and the site's photos.

    ops/live.sh apply_starter.py --site joyce-check --starter maker_studio
    ops/live.sh apply_starter.py --site joyce-check --starter maker_studio --apply [--replace]

Without --apply nothing changes: it lists the pages it would create, keep
or replace. --apply creates the missing pages, unpublished; a page whose
address is taken is kept, unless --replace, which swaps its sections for
the recipe's. Back up real data before --replace.

--design also applies the starter's coordinated header/footer/theme in the
same transaction. A site with existing pages needs --replace-design as an
explicit opt-in (even for planning); this does not replace page content.
Use a disposable development site to review the roofing scaffold. It is
not finished sample copy and must not be published as a real business.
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

from app.cms.starters import STARTERS  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site  # noqa: E402
from app.services.errors import DomainError  # noqa: E402
from app.services.site_starters.apply import apply_starter_db, plan_starter_db  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Put a site starter's pages on a site.")
    parser.add_argument("--site", required=True, help="The site (its slug).")
    parser.add_argument("--starter", required=True, choices=sorted(STARTERS), help="Which starter.")
    parser.add_argument("--apply", action="store_true", help="Create the pages.")
    parser.add_argument("--replace", action="store_true", help="Also swap the sections of pages already there.")
    parser.add_argument("--design", action="store_true", help="Also apply the starter's coordinated header/footer/theme.")
    parser.add_argument("--replace-design", action="store_true", help="Allow --design to change a site that already has pages; keeps content.")
    args = parser.parse_args(argv)
    if args.replace_design and not args.design:
        parser.error("--replace-design requires --design")
    options = {"replace": args.replace, "apply_design": args.design, "replace_design": args.replace_design}
    starter = STARTERS[args.starter]
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site.strip().lower())).scalar_one_or_none()
        if site is None:
            print(f"No site with the slug {args.site!r}", file=sys.stderr)
            return 1
        with use_site(site.id):
            try:
                if not args.apply:
                    report = plan_starter_db(db, starter, **options)
                    print("\n".join([f"{starter.label} on {args.site} would do:", *report.lines()]))
                    print("Nothing was changed. Add --apply to do it.")
                    return 0
                report = apply_starter_db(db, starter, **options)
            except DomainError as exc:
                print(f"Refused: {exc}", file=sys.stderr)
                return 1
    print("\n".join([f"{starter.label} on {args.site}:", *report.lines()]))
    print("New pages are unpublished; fill them in the admin, then publish.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
