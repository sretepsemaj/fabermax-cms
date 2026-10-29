"""Import a Squarespace site into a FaberMax site.

    ops/live.sh import_squarespace.py --site joyce-robins --from joycerobins.com
    ops/live.sh import_squarespace.py --site joyce-robins --from joycerobins.com \
        --apply --contact-email joyce@joycerobins.com

Reads only public pages, as a visitor would. Without --apply nothing is
written to the site: the raw pages and the plan go to
imports/sites/<site>/<run>/ in the data folder, and the summary shows what
FaberMax would create. --apply then downloads the images into the site's
media and creates or updates its pages; the site's other pages stay. Back up
real data first.

A site that was imported before refuses a second --apply, so nothing is
added twice. --apply --replace removes the images the earlier import made,
then imports again.

Onto a starter (templates-plan.md, T4): every page is made of the
starter's templates, and the shop's collections become categories of one
collection, so pieces live at /<collection>/<category>/<slug>:

    ops/live.sh import_squarespace.py --site joyce-robins --from joycerobins.com \
        --starter maker_studio --collection jewelry --apply --fresh

--fresh first removes every page and image of the site (not its settings or
accounts), for a site that is still a test. Back up real data first.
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
from app.services.site_import.apply.fresh import (  # noqa: E402
    clear_site_content_db,
    count_site_content_db,
)
from app.services.site_import.apply.mapping import build_apply_spec  # noqa: E402
from app.services.site_import.apply.onto_starter import build_starter_spec  # noqa: E402
from app.services.site_import.apply.specs import ApplySpec  # noqa: E402
from app.services.site_import.apply.writer import (  # noqa: E402
    ImportAlreadyApplied,
    apply_spec,
    collections_in_use,
)
from app.services.site_import.fetch import HttpFetcher, ImportFetchError  # noqa: E402
from app.services.site_import.preview import preview_lines  # noqa: E402
from app.services.site_import.squarespace.reader import read_squarespace_site  # noqa: E402
from app.services.site_import.workspace import (  # noqa: E402
    import_workspace,
    make_import_run_id,
    save_plan,
)
from app.services.sites.context import use_site  # noqa: E402
from app.utils.slug import slugify  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preview importing a Squarespace site into a FaberMax site.")
    parser.add_argument("--site", required=True, help="The FaberMax site to import into (its slug).")
    parser.add_argument("--from", dest="source", required=True, help="The Squarespace site's address.")
    parser.add_argument("--apply", action="store_true", help="Download the images and create the pages.")
    parser.add_argument(
        "--replace", action="store_true", help="With --apply: remove what an earlier import made, then import again."
    )
    parser.add_argument("--contact-email", default=None, help="The email for the contact page, when the old site hides it.")
    parser.add_argument("--starter", choices=sorted(STARTERS), default=None, help="Build the pages from this starter's templates.")
    parser.add_argument("--collection", default=None, help="With --starter: the collection the shop's collections become categories of (jewelry).")
    parser.add_argument("--collection-label", default=None, help="Its name in the menu; defaults to the collection, capitalized.")
    parser.add_argument("--fresh", action="store_true", help="With --apply: remove every page and image of the site first.")
    parser.add_argument(
        "--galleries-as-series", action="store_true",
        help="With --starter: photo galleries become series (categories) of --collection, as for an artist's site.",
    )
    args = parser.parse_args(argv)
    if args.starter and not args.collection:
        parser.error("--starter needs --collection, such as --collection jewelry")
    if args.galleries_as_series and not args.starter:
        parser.error("--galleries-as-series goes with --starter and --collection")
    if args.fresh and not args.apply:
        parser.error("--fresh only goes with --apply")
    return args


def _spec_lines(spec: ApplySpec) -> list[str]:
    documents = f" and {len(spec.documents)} documents" if spec.documents else ""
    lines = ["", f"In FaberMax: {len(spec.pages)} pages, {len(spec.media)} images{documents}"]
    lines += [f"  {page.path:<28} {page.template:<8} {page.title!r}" for page in spec.pages]
    lines += [f"  {'document':<28} {document.extension:<8} {document.title!r}" for document in spec.documents]
    lines += [f"  - {note}" for note in spec.notes]
    return lines


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site.strip().lower())).scalar_one_or_none()
        if site is None:
            print(f"No site with the slug {args.site!r}", file=sys.stderr)
            return 1
        workspace = import_workspace(site.public_id, make_import_run_id())
        fetcher = HttpFetcher(workspace / "raw")
        try:
            plan = read_squarespace_site(args.source, fetcher)
        except (ImportFetchError, ValueError) as exc:
            print(f"Could not read {args.source}: {exc}", file=sys.stderr)
            return 1
        plan_path = save_plan(workspace, plan)
        if args.starter:
            collection = slugify(args.collection, fallback="collection")
            spec = build_starter_spec(
                plan, STARTERS[args.starter], site_name=site.name, collection=collection,
                collection_label=args.collection_label or collection.replace("-", " ").capitalize(),
                contact_email=args.contact_email, galleries_as_series=args.galleries_as_series,
            )
        else:
            spec = build_apply_spec(plan, site_name=site.name, contact_email=args.contact_email)
        print("\n".join(preview_lines(plan) + _spec_lines(spec)))
        print(f"\nPlan saved to {plan_path}")
        with use_site(site.id):
            if not args.apply:
                now = count_site_content_db(db)
                print(f"The site has {now.pages} pages and {now.images} images now; --apply --fresh would remove them first.")
                taken = collections_in_use(db, spec)
                if taken:
                    print(f"Already imported: {', '.join(taken)}. Add --replace to swap that import for this one.")
                print("Nothing was changed on the site. Add --apply to import it.")
                return 0
            if args.fresh:
                cleared = clear_site_content_db(db)
                print(f"Started over: removed {cleared.pages} pages and {cleared.images} images.")
            try:
                report = apply_spec(db, spec, fetcher, replace=args.replace)
            except (ImportAlreadyApplied, DomainError) as exc:
                print(f"Refused: {exc}", file=sys.stderr)
                return 1
    print("\n".join(["", *report, f"Imported into {args.site}. Review it in the admin before publishing."]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
