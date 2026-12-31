"""Set a site's pages, theme and settings from a content file.

Usage, from the repository root:
  .venv/bin/python backend/app/utils/scripts/apply_site_content.py <site-slug> [--dry-run]
  ops/live.sh apply_site_content.py <site-slug> [--dry-run]

The content file is ops/sites/<site-slug>.json (or --file). An optional
"style_guide" text sets the site's style guide, and optional "header" and
"footer" objects set those choices on top of the saved ones. Pages in it are
created or updated by path; the site's other pages are removed. Everything
goes through the CMS services and request schemas, so it is checked exactly
like an edit in the admin. --dry-run validates the file and prints what
would change without changing anything.

Back up real data before running this against it.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    # Run by hand: the same database as `make backend`. Not on import, so
    # tests never pick up local settings.
    from app.utils.scripts._env import load_local_env

    load_local_env()

from pydantic import ValidationError  # noqa: E402
from sqlalchemy import select  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.models import CmsPage, Site  # noqa: E402
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate  # noqa: E402
from app.schemas.footer import FooterReplace  # noqa: E402
from app.schemas.header_nav import HeaderNavReplace  # noqa: E402
from app.schemas.site_config import SiteConfigUpdate  # noqa: E402
from app.services.cms_pages.commands import (  # noqa: E402
    create_admin_page_db,
    delete_admin_page_db,
    update_admin_page_db,
)
from app.services.errors import DomainError  # noqa: E402
from app.services.footer.commands import replace_footer  # noqa: E402
from app.services.footer.queries import get_footer  # noqa: E402
from app.services.header_nav.commands import replace_header_nav  # noqa: E402
from app.services.header_nav.queries import get_header_nav  # noqa: E402
from app.services.site_config.commands import update_site_config  # noqa: E402
from app.services.site_config.style_guide import set_style_guide  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402

CONTENT_DIR = BACKEND_ROOT.parent / "ops" / "sites"
INVITE = "$invite"


def _action(value: dict[str, Any], invite: str) -> dict[str, Any]:
    href = invite if value.get("href") == INVITE else value.get("href", "")
    return {"label": value.get("label", ""), "target_type": "external_url", "page_id": None, "href": href}


def _page_fields(page: dict[str, Any], invite: str) -> dict[str, Any]:
    """A page from the content file as the admin's request body."""
    slug = page["path"].strip("/").replace("-", "_") or "home"
    sections = []
    for index, section in enumerate(page["sections"], start=1):
        content = dict(section["content"])
        # A slot section keeps its buttons in "values"; older section types at the top.
        if isinstance(content.get("values"), dict):
            content["values"] = dict(content["values"])
        buttons = content["values"] if isinstance(content.get("values"), dict) else content
        for key in ("primary_action", "secondary_action", "action", "second_action"):
            if key in buttons:
                buttons[key] = _action(buttons[key], invite)
        sections.append({"id": f"sec_{slug}_{index}", "type": section["type"], "layout": section["layout"], "content": content})
    return {
        "title": page["title"],
        "path": page["path"],
        "template": page["template"],
        "published": True,
        "show_in_nav": True,
        "nav_label": page["nav_label"],
        "nav_order": page["nav_order"],
        "seo_title": page.get("seo_title"),
        "content": {"schema": "page.sections.v1", "sections": sections,
                    **({"show_page_header": page["show_page_header"]} if "show_page_header" in page else {})},
    }


def _merged(current: dict[str, Any], changes: dict[str, Any]) -> dict[str, Any]:
    """The saved settings with the file's choices on top; the footer's content merges one level down."""
    merged = {key: value for key, value in current.items() if key not in {"id", "updated_at"}}
    for key, value in changes.items():
        merged[key] = {**merged.get(key, {}), **value} if key == "content" and isinstance(value, dict) else value
    return merged


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Set a site's pages, theme and settings from a content file.")
    parser.add_argument("site", help="site slug, such as fabermax")
    parser.add_argument("--file", type=Path, help="content file; defaults to ops/sites/<site>.json")
    parser.add_argument("--dry-run", action="store_true", help="validate and show the changes without making them")
    args = parser.parse_args(argv)

    path = args.file or CONTENT_DIR / f"{args.site}.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    invite = spec.get("invite_href", "")
    try:
        settings = SiteConfigUpdate.model_validate(spec["settings"])
        # Header and footer choices are checked alone here, and on top of the saved ones when applied.
        header, footer = spec.get("header"), spec.get("footer")
        if header is not None:
            HeaderNavReplace.model_validate(header)
        if footer is not None:
            FooterReplace.model_validate(footer)
        pages = [_page_fields(page, invite) for page in spec["pages"]]
        for fields in pages:
            CmsPageCreate.model_validate(fields)
    except ValidationError as error:
        print(f"{path} is not valid:\n{error}", file=sys.stderr)
        return 1

    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == args.site)).scalar_one_or_none()
        if site is None:
            print(f"No site with slug {args.site!r}", file=sys.stderr)
            return 1
        existing = {page.path: page for page in db.execute(select(CmsPage).where(CmsPage.site_id == site.id)).scalars()}
        wanted = {fields["path"] for fields in pages}
        plan = [("update" if fields["path"] in existing else "create", fields["path"]) for fields in pages]
        plan += [("remove", path) for path in sorted(existing) if path not in wanted]
        prefix = "would " if args.dry_run else ""
        for change, page_path in plan:
            print(f"{prefix}{change} {page_path}")
        print(f"{prefix}set theme and settings")
        if header is not None:
            print(f"{prefix}set the header")
        if footer is not None:
            print(f"{prefix}set the footer")
        style_guide = spec.get("style_guide")
        if isinstance(style_guide, str):
            print(f"{prefix}set the style guide")
        if args.dry_run:
            return 0
        try:
            with use_site(site.id):
                update_site_config(db, settings)
                if header is not None:
                    current = get_header_nav(db).model_dump(mode="json")
                    replace_header_nav(db, HeaderNavReplace.model_validate(_merged(current, header)))
                if footer is not None:
                    current = get_footer(db).model_dump(mode="json")
                    replace_footer(db, FooterReplace.model_validate(_merged(current, footer)))
                if isinstance(style_guide, str):
                    set_style_guide(db, style_guide)
                for fields in pages:
                    page = existing.get(fields["path"])
                    if page is None:
                        create_admin_page_db(db, CmsPageCreate.model_validate(fields))
                    else:
                        update_admin_page_db(db, page, CmsPageUpdate.model_validate(fields))
                for page_path, page in existing.items():
                    if page_path not in wanted:
                        delete_admin_page_db(db, page)
        except DomainError as error:
            print(f"Refused: {error.message}", file=sys.stderr)
            return 1
    print(f"Applied {path.name} to {args.site}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
