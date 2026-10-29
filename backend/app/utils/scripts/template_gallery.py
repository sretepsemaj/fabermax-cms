"""Build or refresh a site's templates page: every built-in template in every look.

    ops/live.sh template_gallery.py --site joyce-robins
    make screenshots site=joyce-check label=templates

The page lives at /templates, published but out of the menu, with sample
words and the site's own photos and first collection. Run it on a working
copy of a site (joyce-check) rather than one whose pages are published to
the world; delete the page in the admin when done with it.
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
from app.services.cms_pages.template_gallery import write_template_gallery_db  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a site's templates reference page.")
    parser.add_argument("--site", required=True, help="The site (its slug).")
    args = parser.parse_args(argv)
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site.strip().lower())).scalar_one_or_none()
        if site is None:
            print(f"No site with the slug {args.site!r}", file=sys.stderr)
            return 1
        with use_site(site.id):
            path = write_template_gallery_db(db)
    print(f"The templates page is at {path} on {args.site}, out of the menu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
