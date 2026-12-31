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

Every import makes Picture First pages from the old site's own pages
(DES-ONE-6). A shop without a collection page of its own needs --collection,
which names the gallery its products go in:

    ops/live.sh import_squarespace.py --site joyce-robins --from joycerobins.com \
        --collection jewelry --apply --fresh

--fresh first removes every page and image of the site (not its settings or
accounts), for a site that is still a test. Back up real data first.

From an earlier import's saved pages and assets, without requesting any old page:

    ops/live.sh import_squarespace.py --site joyce-robins \
        --saved /path/to/imports/sites/site/run --apply

Saved imports acquire every image and document before changing the site. The
new plan is saved in a separate run; the saved source is never changed.

From another site already in FaberMax (services/site_import/cms_site), into a
new Picture First site; the source site is only read, its pictures are copied:

    ops/live.sh admin_access.py create-site "Wendy Foster Creative" --slug wendyfostercreative
    ops/live.sh import_squarespace.py --site wendyfostercreative --copy-site wendy-foster-creative
    ops/live.sh import_squarespace.py --site wendyfostercreative --copy-site wendy-foster-creative --apply

The copy also gives the new site the source site's colours, fonts, header and logo.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy import select

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site, SiteConfig  # noqa: E402
from app.services.errors import DomainError  # noqa: E402
from app.services.site_import.acquired import AcquiredFetcher  # noqa: E402
from app.services.site_import.apply.descriptions import prepare_descriptions  # noqa: E402
from app.services.site_import.apply.drawing import check_import, save_check_report  # noqa: E402
from app.services.site_import.apply.fresh import (  # noqa: E402
    clear_site_content_db,
    count_site_content_db,
)
from app.services.site_import.apply.picture_first import build_picture_first_spec  # noqa: E402
from app.services.site_import.apply.picture_first_shop import CollectionRequired  # noqa: E402
from app.services.site_import.apply.specs import ApplySpec  # noqa: E402
from app.services.site_import.apply.text_chunks import TextLimitError  # noqa: E402
from app.services.site_import.apply.writer import (  # noqa: E402
    ImportAlreadyApplied,
    _download_url,
    apply_spec,
    collections_in_use,
)
from app.services.site_import.cms_site.look import copy_look  # noqa: E402
from app.services.site_import.cms_site.reader import SiteMediaFetcher, read_cms_site  # noqa: E402
from app.services.site_import.fetch import (  # noqa: E402
    DOCUMENT_MAX_BYTES,
    Fetcher,
    HttpFetcher,
    ImportFetchError,
)
from app.services.site_import.look import prepare_look  # noqa: E402
from app.services.site_import.preview import preview_lines  # noqa: E402
from app.services.site_import.saved import SavedFetcher, saved_source_url  # noqa: E402
from app.services.site_import.squarespace.reader import (  # noqa: E402
    read_squarespace_site,
    site_base_url,
)
from app.services.site_import.web.urls import public_opener  # noqa: E402
from app.services.site_import.workspace import (  # noqa: E402
    import_workspace,
    make_import_run_id,
    save_plan,
)
from app.services.sites.context import use_site  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preview importing a Squarespace site into a FaberMax site.")
    parser.add_argument("--site", required=True, help="The FaberMax site to import into (its slug).")
    parser.add_argument("--from", dest="source", default=None, help="The Squarespace site's address.")
    parser.add_argument("--saved", type=Path, default=None, metavar="RUN_FOLDER", help="Or an earlier import's saved run.")
    parser.add_argument("--copy-site", default=None, metavar="SLUG", help="Or another site in FaberMax, which is only read.")
    parser.add_argument("--look-only", action="store_true", help="Read/apply presentation only on an existing Picture First site.")
    parser.add_argument("--apply", action="store_true", help="Download the images and create the pages.")
    parser.add_argument(
        "--replace", action="store_true", help="With --apply: remove what an earlier import made, then import again."
    )
    parser.add_argument("--contact-email", default=None, help="The email for the contact page, when the old site hides it.")
    parser.add_argument("--collection", default=None, help="The collection for a shop without a collection page of its own (jewelry).")
    parser.add_argument("--fresh", action="store_true", help="With --apply: remove every page and image of the site first.")
    args = parser.parse_args(argv)
    if sum(value is not None for value in (args.source, args.saved, args.copy_site)) != 1:
        parser.error("give exactly one of --from, --saved and --copy-site")
    if args.look_only:
        incompatible = [name for name in ("copy_site", "collection", "contact_email") if getattr(args, name) is not None]
        incompatible += [name for name in ("replace", "fresh") if getattr(args, name)]
        if incompatible:
            parser.error("--look-only is incompatible with " + ", ".join("--" + name.replace("_", "-") for name in incompatible))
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
        identity = db.scalar(select(SiteConfig.identity_json).where(SiteConfig.site_id == site.id)) or {}
        source_site = None
        if args.copy_site is not None:
            source_site = db.execute(select(Site).where(Site.slug == args.copy_site.strip().lower())).scalar_one_or_none()
            if source_site is None:
                print(f"No site with the slug {args.copy_site!r} to copy", file=sys.stderr)
                return 1
            if source_site.id == site.id:
                print("A site cannot be copied into itself; nothing changed.", file=sys.stderr)
                return 1
        workspace = import_workspace(site.public_id, make_import_run_id())
        workspace.mkdir(parents=True, exist_ok=True)
        fetcher: Fetcher
        if args.saved is not None:
            fetcher = SavedFetcher(args.saved)
            try:
                args.source = saved_source_url(args.saved)
            except ImportFetchError as exc:
                print(f"Could not read {args.saved}: {exc}", file=sys.stderr)
                return 1
            print(f"Reading saved folder {args.saved} (source {args.source})")
        elif source_site is not None:
            fetcher = SiteMediaFetcher(db, source_site)
        else:
            fetcher = HttpFetcher(workspace / "raw")
        look = None
        if source_site is None:
            try:
                with use_site(site.id):
                    look = prepare_look(db, site_base_url(args.source), fetcher,
                                        fetcher if args.saved else lambda: HttpFetcher(workspace / "raw", opener=public_opener()),
                                        required=args.look_only)
                look.save_report(workspace)
                print("\n".join(look.lines()))
            except (ImportFetchError, ValueError, HTTPException, DomainError) as exc:
                failure = {"items": [{"item": item, "found": None, "set": None,
                                      "reason": f"Not applied; source look preparation failed: {exc}"}
                                     for item in ("source look", "colours", "font.primary", "font.heading", "font.brand", "font.nav",
                                                  "title", "logo", "header.layout", "header.case", "header.spacing")], "mode": "refused"}
                (workspace / "look-report.json").write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
                print(f"Look not read: {exc}. Nothing was changed.", file=sys.stderr)
                return 1
        if args.look_only:
            assert look is not None
            (workspace / "plan.json").write_text(json.dumps({"source_url": args.source, "look_only": True}) + "\n", encoding="utf-8")
            if args.apply:
                with use_site(site.id):
                    look.apply(db)
                look.save_report(workspace, applied=True)
                print("Look applied; content and media unchanged.")
            else:
                print("Look preview only; nothing changed. Add --apply to set these choices.")
            return 0
        try:
            plan = read_cms_site(db, source_site) if source_site is not None else read_squarespace_site(args.source, fetcher)
        except (ImportFetchError, ValueError) as exc:
            print(f"Could not read {args.saved or args.copy_site or args.source}: {exc}", file=sys.stderr)
            return 1
        plan_path = save_plan(workspace, plan)
        try:
            spec = build_picture_first_spec(plan, contact_email=args.contact_email, collection=args.collection)
        except CollectionRequired as exc:
            print(f"{exc} Nothing was changed on the site.", file=sys.stderr)
            return 1
        except TextLimitError as exc:
            save_check_report(workspace, [{"location": exc.page, "message": str(exc),
                                          "details": {"sectionId": exc.section_id, "part": "text body"}}])
            print(f"{exc.page}: {exc}. Nothing was changed on the site.", file=sys.stderr)
            return 1
        except ValueError as exc:
            print(f"Doorway import refused: {exc}. Nothing was changed on the site.", file=sys.stderr)
            return 1
        prepare_descriptions(spec, (look.settings.identity.site_name if look and look.settings.identity else None) or identity.get("site_name") or site.name)
        (workspace / "not-moved.json").write_text(json.dumps(spec.not_moved, indent=2) + "\n", encoding="utf-8")
        fetcher = AcquiredFetcher(fetcher)
        print("\n".join(preview_lines(plan) + _spec_lines(spec)))
        print(f"\nPlan saved to {plan_path}")
        with use_site(site.id):
            failures = _saved_preflight(spec, fetcher)
            if failures:
                save_check_report(workspace, [{"location": "/", "message": failure.strip(),
                                              "details": {"part": "asset acquisition"}} for failure in failures])
                print("Picture First import stopped before changing the site:\n" + "\n".join(failures), file=sys.stderr)
                print("--apply would be refused.")
                _not_moved(spec)
                return 1
            prepared, issues, operational = check_import(
                db, spec, fetcher, workspace, fresh=args.fresh, replace=args.replace, look=look)
            if prepared:
                print(prepared.seo_summary)
            if issues:
                for issue in issues:
                    print(f"{issue['location']}: {issue['message']} ({issue['details']})", file=sys.stderr)
                print("Nothing was changed on the site. --apply would be refused by the Picture First check.")
                _not_moved(spec)
                return 1 if args.apply or operational else 0
            print("Picture First check passed; applying is allowed by this check.")
            if not args.apply:
                now = count_site_content_db(db)
                print(f"The site has {now.pages} pages and {now.images} images now; --apply --fresh would remove them first.")
                taken = collections_in_use(db, spec)
                if taken:
                    print(f"Already imported: {', '.join(taken)}. Add --replace to swap that import for this one.")
                print("Nothing was changed on the site. Add --apply to import it.")
                _not_moved(spec)
                return 0
            if args.fresh:
                cleared = clear_site_content_db(db)
                print(f"Started over: removed {cleared.pages} pages and {cleared.images} images.")
            try:
                report = apply_spec(db, spec, fetcher, replace=args.replace, prepared=prepared)
            except (ImportAlreadyApplied, DomainError) as exc:
                print(f"Refused: {exc}", file=sys.stderr)
                return 1
            if source_site is not None:
                report = [*report, *copy_look(db, source_site)]
            if look is not None:
                look.apply(db)
                look.save_report(workspace, applied=True)
                report = [*report, "Old site look applied (look-report.json)."]
    print("\n".join(["", *report, f"Imported into {args.site}. Review it in the admin before publishing."]))
    _not_moved(spec)
    return 0


def _not_moved(spec: ApplySpec) -> None:
    for record in spec.not_moved:
        identity = ": ".join(record[key] for key in ("item", "part") if record.get(key))
        print(f"{record['page']}: {record['reason']} ({identity})" + (f" — {record['text']}" if record.get("text") else ""))


def _saved_preflight(spec: ApplySpec, fetcher: Fetcher) -> list[str]:
    """Acquire the final spec before any destructive or committing service runs."""
    failures = []
    for media in spec.media:
        try:
            fetcher.get_file(_download_url(media.image_url))
        except ImportFetchError as exc:
            failures.append(f"  Image unavailable: {media.title or media.image_url} ({exc})")
    for document in spec.documents:
        try:
            fetcher.get_file(document.url, max_bytes=DOCUMENT_MAX_BYTES)
        except ImportFetchError as exc:
            failures.append(f"  Document unavailable: {document.title or document.url} ({exc})")
    return failures


if __name__ == "__main__":
    raise SystemExit(main())
