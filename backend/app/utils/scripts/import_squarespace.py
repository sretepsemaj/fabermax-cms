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

A starter with a design family (gallery_jeweler) also dresses the site in it,
in the same run: header, footer, colours, fonts, and its store page layout
(--keep-design keeps the site's own look). The colours are the old site's
own, read from its stylesheets and made readable (--family-colors keeps the
family's colours instead). One command for a demo:

    .venv/bin/python backend/app/utils/scripts/import_squarespace.py --site <slug> --from https://their-old-site.com \
        --starter gallery_jeweler --collection jewelry --apply --fresh

Onto a starter (templates-plan.md, T4): every page is made of the
starter's templates, and the shop's collections become categories of one
collection, so pieces live at /<collection>/<category>/<slug>:

    ops/live.sh import_squarespace.py --site joyce-robins --from joycerobins.com \
        --starter maker_studio --collection jewelry --apply --fresh

--fresh first removes every page and image of the site (not its settings or
accounts), for a site that is still a test. Back up real data first.

Organized by Orion (templates-plan.md, T5; orion/workflows/import-organizer.md):
--orion asks the import organizer to plan the pages (which to keep, merge or
drop, and which templates and looks make each one), filled with the old
site's own words, photos and documents. The collection is made by code as
above. The plan is shown and saved as outline.json in the run's folder;
nothing is written without --apply. To apply the plan you reviewed, without
asking Orion again or reading the old site again, give --outline latest (or
a run folder) instead of --orion:

    ops/live.sh import_squarespace.py --site mary-silverwood --from marysilverwood.com \
        --starter maker_studio --collection pastels --galleries-as-series --orion
    ops/live.sh import_squarespace.py --site mary-silverwood --from marysilverwood.com \
        --starter maker_studio --collection pastels --galleries-as-series --outline latest --apply --fresh

From an earlier import's saved pages and assets, without requesting any old page:

    ops/live.sh import_squarespace.py --site joyce-robins \
        --saved /path/to/imports/sites/site/run --apply

Saved imports acquire every image and document before changing the site. The
new plan is saved in a separate run; the saved source is never changed.

From a folder of the artist's own files instead of a website
(services/site_import/folder): each subfolder of photos is a series, named
pieces without prices; a subfolder with a .txt file is a page:

    ops/live.sh import_squarespace.py --site wendy-foster-creative \
        --folder /path/to/wendy_larger_than_life --starter maker_studio --collection gallery \
        --collection-label Series --apply --replace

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

from app.cms.starters import DEFAULT_STARTER, STARTERS, SiteStarter  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site, SiteConfig  # noqa: E402
from app.schemas.site_import import ImportPlan  # noqa: E402
from app.services.errors import DomainError  # noqa: E402
from app.services.orion.site_organizer import organize_import  # noqa: E402
from app.services.redirects.commands import save_redirects  # noqa: E402
from app.services.redirects.from_import import redirects_from_plan  # noqa: E402
from app.services.site_import.acquired import AcquiredFetcher  # noqa: E402
from app.services.site_import.apply.descriptions import prepare_descriptions  # noqa: E402
from app.services.site_import.apply.drawing import check_import, save_check_report  # noqa: E402
from app.services.site_import.apply.fresh import (  # noqa: E402
    clear_site_content_db,
    count_site_content_db,
)
from app.services.site_import.apply.mapping import build_apply_spec  # noqa: E402
from app.services.site_import.apply.onto_starter import (  # noqa: E402
    build_starter_spec,
    dress_galleries,
)
from app.services.site_import.apply.outline import (  # noqa: E402
    CollectionTarget,
    OutlineRefused,
    build_outlined_spec,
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
from app.services.site_import.colors import (  # noqa: E402
    dress_in_old_colors_db,
    old_colors_lines,
    palette_from_old_site,
    read_old_site_colors,
)
from app.services.site_import.fetch import (  # noqa: E402
    DOCUMENT_MAX_BYTES,
    Fetcher,
    HttpFetcher,
    ImportFetchError,
)
from app.services.site_import.folder.reader import FolderFetcher, read_folder  # noqa: E402
from app.services.site_import.look import prepare_look  # noqa: E402
from app.services.site_import.preview import preview_lines  # noqa: E402
from app.services.site_import.saved import SavedFetcher, saved_source_url  # noqa: E402
from app.services.site_import.squarespace.reader import (  # noqa: E402
    read_squarespace_site,
    site_base_url,
)
from app.services.site_import.web.urls import public_opener  # noqa: E402
from app.services.site_import.workspace import (  # noqa: E402
    OUTLINE_FILE,
    PLAN_FILE,
    import_workspace,
    latest_run_with,
    load_plan,
    make_import_run_id,
    save_outline,
    save_plan,
)
from app.services.site_starters.design import family_for, stage_design_db  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402
from app.utils.slug import slugify  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preview importing a Squarespace site into a FaberMax site.")
    parser.add_argument("--site", required=True, help="The FaberMax site to import into (its slug).")
    parser.add_argument("--from", dest="source", default=None, help="The Squarespace site's address.")
    parser.add_argument("--folder", type=Path, default=None, help="Or a folder of the artist's own files.")
    parser.add_argument("--saved", type=Path, default=None, metavar="RUN_FOLDER", help="Or an earlier import's saved run.")
    parser.add_argument("--copy-site", default=None, metavar="SLUG", help="Or another site in FaberMax, which is only read.")
    parser.add_argument("--look-only", action="store_true", help="Read/apply presentation only on an existing Picture First site.")
    parser.add_argument("--apply", action="store_true", help="Download the images and create the pages.")
    parser.add_argument(
        "--replace", action="store_true", help="With --apply: remove what an earlier import made, then import again."
    )
    parser.add_argument("--contact-email", default=None, help="The email for the contact page, when the old site hides it.")
    parser.add_argument("--starter", choices=sorted(STARTERS), default=None, help="Build the pages from this starter's templates; with --collection, gallery_flow unless named.")
    parser.add_argument("--collection", default=None, help="Collection for Picture First shops without a source hub, or for --starter (jewelry).")
    parser.add_argument("--collection-label", default=None, help="Its name in the menu; defaults to the collection, capitalized.")
    parser.add_argument("--fresh", action="store_true", help="With --apply: remove every page and image of the site first.")
    parser.add_argument(
        "--keep-design", action="store_true",
        help="With --starter: keep the site's header, footer, colours and fonts instead of the starter's family.",
    )
    parser.add_argument(
        "--family-colors", action="store_true",
        help="With --starter: the family's own colours instead of the old site's.",
    )
    parser.add_argument(
        "--galleries-as-series", action="store_true",
        help="With --starter: photo galleries become series (categories) of --collection, as for an artist's site.",
    )
    parser.add_argument("--orion", action="store_true", help="With --starter: Orion plans the pages; see the notes above.")
    parser.add_argument(
        "--outline", default=None,
        help="With --starter: apply the plan saved by an earlier --orion run: latest, or that run's folder.",
    )
    args = parser.parse_args(argv)
    if sum(value is not None for value in (args.source, args.folder, args.saved, args.copy_site)) != 1:
        parser.error("give exactly one of --from, --folder, --saved and --copy-site")
    if args.look_only:
        incompatible = [name for name in ("folder", "copy_site", "starter", "collection", "collection_label", "contact_email", "outline") if getattr(args, name) is not None]
        incompatible += [name for name in ("replace", "fresh", "keep_design", "family_colors", "galleries_as_series", "orion") if getattr(args, name)]
        if incompatible:
            parser.error("--look-only is incompatible with " + ", ".join("--" + name.replace("_", "-") for name in incompatible))
    if args.collection and not args.starter:
        # A maker's site, with a collection, is built from the default Style (Gallery flow).
        args.starter = DEFAULT_STARTER
    if (args.orion or args.outline) and not args.starter:
        parser.error("--orion and --outline go with --starter and --collection")
    if args.orion and args.outline:
        parser.error("--orion asks Orion for a new plan; --outline uses a saved one. Give one of them.")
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
        identity = db.scalar(select(SiteConfig.identity_json).where(SiteConfig.site_id == site.id)) or {}
        picture_first = args.folder is None
        source_site = None
        if args.copy_site is not None:
            source_site = db.execute(select(Site).where(Site.slug == args.copy_site.strip().lower())).scalar_one_or_none()
            if source_site is None:
                print(f"No site with the slug {args.copy_site!r} to copy", file=sys.stderr)
                return 1
            if source_site.id == site.id:
                print("A site cannot be copied into itself; nothing changed.", file=sys.stderr)
                return 1
        if args.look_only and not picture_first:
            print("--look-only requires an existing Picture First site; nothing changed.", file=sys.stderr)
            return 1
        # The source topology wins over an optional organizer outline or starter.
        if picture_first:
            args.outline = None
            args.orion = False
        workspace = import_workspace(site.public_id, make_import_run_id())
        if picture_first:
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
            fetcher = FolderFetcher(args.folder) if args.folder else HttpFetcher(workspace / "raw")
        look = None
        if picture_first and source_site is None:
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
        outline = None
        if args.outline:
            saved = latest_run_with(site.public_id, OUTLINE_FILE) if args.outline == "latest" else Path(args.outline)
            if (saved is None or not (saved / OUTLINE_FILE).is_file()
                    or (args.saved is None and not (saved / PLAN_FILE).is_file())):
                print(f"No saved Orion plan at {args.outline!r}; run with --orion first.", file=sys.stderr)
                return 1
            outline = json.loads((saved / OUTLINE_FILE).read_text(encoding="utf-8"))
            if args.saved is None:
                plan = load_plan(saved)
                plan_path = saved / PLAN_FILE
        if not args.outline or args.saved is not None:
            try:
                if source_site is not None:
                    plan = read_cms_site(db, source_site)
                elif args.folder:
                    plan = read_folder(args.folder)
                else:
                    plan = read_squarespace_site(args.source, fetcher, picture_first=picture_first)
            except (ImportFetchError, ValueError) as exc:
                print(f"Could not read {args.saved or args.folder or args.copy_site or args.source}: {exc}", file=sys.stderr)
                return 1
            plan_path = save_plan(workspace, plan)
        if picture_first:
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
        elif args.starter:
            collection = slugify(args.collection, fallback="collection")
            label = args.collection_label or collection.replace("-", " ").capitalize()
            target = CollectionTarget(key=collection, label=label, galleries_as_series=args.galleries_as_series)
            if args.orion:
                spec = _organized(plan, STARTERS[args.starter], target, workspace, site.name, args.contact_email)
                if spec is None:
                    return 1
                dress_galleries(spec, STARTERS[args.starter])
            elif outline is not None:
                try:
                    spec = build_outlined_spec(plan, outline, STARTERS[args.starter], target, site_name=site.name)
                except OutlineRefused as exc:
                    print(f"The saved plan cannot be used: {exc}", file=sys.stderr)
                    return 1
                print("\n".join(_outline_lines(outline)))
                dress_galleries(spec, STARTERS[args.starter])
            else:
                spec = build_starter_spec(
                    plan, STARTERS[args.starter], site_name=site.name, collection=collection, collection_label=label,
                    contact_email=args.contact_email, galleries_as_series=args.galleries_as_series,
                )
        else:
            spec = build_apply_spec(plan, site_name=site.name, contact_email=args.contact_email)
        starter = STARTERS[args.starter] if args.starter and not picture_first else None
        dressed = starter is not None and bool(starter.family_key) and not args.keep_design
        palette, colors_lines = _old_colors(args, fetcher, workspace, starter) if dressed else (None, [])
        print("\n".join(preview_lines(plan) + _spec_lines(spec) + colors_lines))
        print(f"\nPlan saved to {plan_path}")
        with use_site(site.id):
            prepared = None
            if picture_first:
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
                after = " To apply this plan: the same command with --outline latest --apply instead of --orion." if args.orion else ""
                print(f"Nothing was changed on the site. Add --apply to import it.{after}")
                _not_moved(spec)
                return 0
            if args.saved is not None and not picture_first:
                failures = _saved_preflight(spec, fetcher)
                if failures:
                    print("Saved import stopped before changing the site:\n" + "\n".join(failures), file=sys.stderr)
                    return 1
            if args.fresh:
                cleared = clear_site_content_db(db)
                print(f"Started over: removed {cleared.pages} pages and {cleared.images} images.")
            try:
                report = apply_spec(db, spec, fetcher, replace=args.replace, **({"prepared": prepared} if picture_first else {}))
            except (ImportAlreadyApplied, DomainError) as exc:
                print(f"Refused: {exc}", file=sys.stderr)
                return 1
            if source_site is not None:
                report = [*report, *copy_look(db, source_site)]
            if look is not None:
                look.apply(db)
                look.save_report(workspace, applied=True)
                report = [*report, "Old site look applied (look-report.json)."]
            # Old links keep working: each old address and where its page is now.
            if not picture_first:
                saved = save_redirects(db, redirects_from_plan(db, plan))
                report = [*report, f"Old links: {saved} old addresses now lead to their new pages."]
            # One command, a finished look: the starter's family dresses the site,
            # in the old site's colours.
            if dressed and starter is not None:
                stage_design_db(db, starter)
                if palette is not None:
                    dress_in_old_colors_db(db, palette, family_for(starter))
                db.commit()
                colours = "the old site's colours" if palette is not None else "its own colours"
                report = [*report, f"Design: the {starter.label} look (header, footer, fonts) is on the site, in {colours}."]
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


def _old_colors(
    args: argparse.Namespace, fetcher: Fetcher, workspace: Path, starter: SiteStarter | None,
) -> tuple[dict | None, list[str]]:
    """The old site's palette for the family, and lines that show it; none for a
    folder, with --family-colors, or when the old site's colours cannot be read."""
    if args.source is None or args.family_colors or starter is None:
        return None, []
    try:
        found, notes = read_old_site_colors(
            site_base_url(args.source), fetcher,
            fetcher if args.saved is not None else HttpFetcher(workspace / "raw", opener=public_opener()),
        )
    except (ImportFetchError, ValueError) as exc:
        return None, ["", f"Old site colors not read ({exc}); the design's own colors stay."]
    palette = palette_from_old_site(found, family_for(starter))
    return palette, [*old_colors_lines(found, palette), *(f"  - {note}" for note in notes)]


def _organized(
    plan: ImportPlan, starter: SiteStarter, target: CollectionTarget, workspace: Path, site_name: str, contact_email: str | None,
) -> ApplySpec | None:
    """Orion's plan for the pages, shown and saved; None when there is none to use."""
    print("Asking Orion to plan the pages; this takes a few minutes...", flush=True)
    organized = organize_import(plan, starter, target, site_name=site_name, contact_email=contact_email)
    cost = (f"Orion ({organized.model}): {organized.attempts} call{'s' if organized.attempts > 1 else ''}, "
            f"{organized.input_tokens} tokens in ({organized.cached_tokens} cached), {organized.output_tokens} out; "
            f"{organized.seconds:.0f}s")
    if organized.outline is not None:
        path = save_outline(workspace, organized.outline)
        print(f"Orion's answer saved to {path}")
    if organized.status != "organized" or organized.spec is None:
        print("\n".join([cost, f"Orion could not plan the pages ({organized.status}):",
                         *(f"  - {problem}" for problem in organized.problems)]), file=sys.stderr)
        return None
    assert organized.outline is not None
    print("\n".join([*_outline_lines(organized.outline), "", cost]))
    return organized.spec


def _outline_lines(outline: dict) -> list[str]:
    lines = ["", "Orion's plan:", f"  {outline.get('summary', '')}", ""]
    for page in outline.get("pages", []):
        sources = ", ".join(page.get("from_pages") or []) or "nothing"
        lines.append(f"  {page['path']:<20} {page['title']!r} (from {sources})")
        lines += [f"      {section['template']} ({section['variant']})" for section in page.get("sections", [])]
    lines.append(f"  Menu: {' | '.join(outline.get('menu', []))}")
    lines += [f"  Dropped {item['path']}: {item['reason']}" for item in outline.get("dropped", [])]
    return lines


if __name__ == "__main__":
    raise SystemExit(main())
