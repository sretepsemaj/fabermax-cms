"""Ask the section builder for a section, see it, and add it to a page.

    ops/live.sh build_section.py --site joyce-robins \
        --request "my newest necklace large on the left, its story on the right" \
        --image <media file key> --copy-file story.txt
    ops/live.sh build_section.py --site joyce-robins --saved <file> --page / --apply

Without --apply nothing changes on the site: the section is saved to
orion/sections/<site public id>/ in the data folder, and the summary shows
what it is and what it cost. --saved adds a section saved earlier without
asking the model again, so an approved section costs one call. Operators
only for now; each call is logged with its tokens (view_orion_log.py).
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

from app.core.config import DATA_DIR  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site  # noqa: E402
from app.services.cms_pages.sections import add_page_section_db  # noqa: E402
from app.services.errors import DomainError  # noqa: E402
from app.services.orion.section_builder import (  # noqa: E402
    SectionBuild,
    SectionRequest,
    UnknownImage,
    build_section,
)
from app.services.sites.context import use_site  # noqa: E402
from app.utils.time import utc_now  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a section with the section builder agent.")
    parser.add_argument("--site", required=True, help="The site (its slug).")
    parser.add_argument("--request", default="", help="What the section should be, in plain words.")
    parser.add_argument("--copy-file", type=Path, default=None, help="A text file with the words to use.")
    parser.add_argument("--image", action="append", default=[], help="A media file key to use; repeat for more.")
    parser.add_argument("--saved", type=Path, default=None, help="A section saved by an earlier run, instead of a new one.")
    parser.add_argument("--page", default="/", help="The page to add it to, by path (default: the home page).")
    parser.add_argument("--apply", action="store_true", help="Add the section to the end of the page.")
    args = parser.parse_args(argv)
    if not args.saved and not args.request.strip():
        parser.error("give --request, or --saved with a section from an earlier run")
    return args


def _summary(build: SectionBuild) -> list[str]:
    lines = [
        f"Status: {build.status} after {build.attempts} call(s) to {build.model}",
        f"Tokens: {build.input_tokens} in ({build.cached_tokens} cached), {build.output_tokens} out; {build.seconds:.1f}s",
    ]
    if build.section:
        slots = ", ".join(f"{slot['name']} ({slot['kind']})" for slot in build.section["content"]["slots"])
        lines += [f"Section: {build.description}", f"Tags: {', '.join(build.tags)}", f"Slots: {slots}"]
    if build.notes:
        lines.append(f"Notes: {build.notes}")
    lines += [f"Problem: {problem}" for problem in build.problems]
    return lines


def _save(site: Site, build: SectionBuild) -> Path:
    folder = DATA_DIR / "orion" / "sections" / site.public_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"section-{utc_now().strftime('%Y%m%d%H%M%S')}.json"
    record = {"description": build.description, "tags": build.tags, "notes": build.notes, "section": build.section}
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site.strip().lower())).scalar_one_or_none()
        if site is None:
            print(f"No site with the slug {args.site!r}", file=sys.stderr)
            return 1
        with use_site(site.id):
            if args.saved:
                section = json.loads(args.saved.read_text(encoding="utf-8"))["section"]
            else:
                copy = args.copy_file.read_text(encoding="utf-8") if args.copy_file else ""
                request = SectionRequest(request=args.request, copy=copy, image_keys=args.image)
                try:
                    build = build_section(db, request)
                except UnknownImage as exc:
                    print(f"Refused: {exc}", file=sys.stderr)
                    return 1
                print("\n".join(_summary(build)))
                if build.section is None:
                    return 1
                section = build.section
                print(f"Saved to {_save(site, build)}")
            if not args.apply:
                print("Nothing was changed on the site. Add --apply (or --saved <file> --apply) to add it.")
                return 0
            try:
                add_page_section_db(db, args.page, section, may_edit_layouts=True)
            except DomainError as exc:
                print(f"Refused: {exc}", file=sys.stderr)
                return 1
    print(f"Added to {args.page} on {args.site}. Look at it in the admin; remove it there if it is not right.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
