"""Plan (or atomically apply) settings representing the original Picture First header, menu and footer drawing."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.engine import make_url

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))


def preserve(slug: str, apply: bool) -> None:
    from app.core.config import DATA_DIR, DATABASE_URL

    url = make_url(DATABASE_URL)
    if not DATA_DIR.is_dir() or (url.get_backend_name() == "sqlite" and not Path(url.database or "").is_file()):
        raise ValueError("No existing installation/database")

    from app.db import SessionLocal
    from app.models import CmsPage, FooterSettings, HeaderNavSettings, Site, SiteConfig
    from app.schemas.footer import FooterReplace
    from app.schemas.header_nav import HeaderNavReplace

    def rows(statement):
        return statement.with_for_update() if apply else statement

    with SessionLocal() as db:
        site = db.scalar(rows(select(Site).where(Site.slug == slug)))
        if site is None:
            raise ValueError(f"Unknown site: {slug}")
        config = db.scalar(rows(select(SiteConfig).where(SiteConfig.site_id == site.id)))
        identity = config.identity_json if config else {}
        # This preservation tool recreates the *historical* Picture First chrome.
        # Its provenance check is not a switch for today's visitor renderer.
        if identity.get("page_design") != "picture_first":
            raise ValueError(f"{slug}: not a Picture First site")
        header = db.scalar(rows(select(HeaderNavSettings).where(HeaderNavSettings.site_id == site.id)))
        if header is None:
            raise ValueError(f"{slug}: missing header settings")
        old = HeaderNavReplace.model_validate(header, from_attributes=True)
        target = HeaderNavReplace(layout_preset="picture-first", sticky=False)
        header_kept = old.layout_preset == "picture-first"
        plan: list[tuple[HeaderNavSettings | CmsPage | FooterSettings, str, str, object]] = [] if header_kept else [
            (header, "header", k, v) for k, v in target.model_dump().items()
        ]
        if not header_kept and identity.get("look") == "own":
            if old.layout_preset in {"stacked-centered", "logo-site-center-links-below-center"}:
                raise ValueError(f"{slug}: original centred own-look header is not representable")
            for key in ("brand_font_size", "brand_font_weight", "brand_letter_spacing", "nav_font_size", "nav_font_weight",
                        "nav_letter_spacing", "nav_text_transform", "link_spacing"):
                if getattr(old, key) != getattr(target, key):
                    raise ValueError(f"{slug}: own-look {key} is not representable without changing stored lettering")

        pages = [] if header_kept else list(db.scalars(rows(select(CmsPage).where(CmsPage.site_id == site.id).order_by(CmsPage.id))))
        parent_ids = {p.nav_parent_id for p in pages if p.nav_parent_id is not None}
        visible_parents = {p.id for p in pages if p.published and p.show_in_nav and p.nav_parent_id is None}
        for page in pages:
            if page.id in parent_ids:
                plan.append((page, page.path, "show_children_as_dropdown", False))
            if not page.published:
                continue
            if page.template == "home":
                if page.show_in_nav:
                    raise ValueError(f"{slug}: enabled Home cannot preserve the original Home header")
                content = page.content_json
                sections = content.get("sections", []) if isinstance(content, dict) else content
                if any(s.get("layout") == "slot_section.doorways" and s.get("content", {}).get("values", {}).get("doors")
                       for s in sections or []):
                    raise ValueError(f"{slug}: door alignment changed; a byte-identical Home is not representable")
            if page.nav_parent_id is not None and page.show_in_nav and page.nav_parent_id not in visible_parents:
                raise ValueError(f"{slug}: promoted menu link {page.path} cannot be preserved")

        footer = db.scalar(rows(select(FooterSettings).where(FooterSettings.site_id == site.id)))
        new_row = footer is None
        if footer is None:
            footer = FooterSettings(site_id=site.id, show_site_name=True, content_json={})
        tagline = (identity.get("tagline") or "").strip()
        content = dict(footer.content_json or {})
        # Keep hidden owner copy. Only replace the stored tagline when there
        # was a visible identity tagline to reproduce.
        if tagline:
            content["tagline"] = tagline
        preserved = FooterReplace(layout_preset="picture-first", content_width="full",
                                  show_site_name=footer.show_site_name, show_copyright=False,
                                  show_tagline=bool(tagline))
        plan.extend((footer, "footer", key, value) for key, value in preserved.model_dump(exclude={"content"}).items())
        plan.append((footer, "footer", "content_json", content))

        changes = [entry for entry in plan if getattr(entry[0], entry[2]) != entry[3]]
        print(f"{slug}: {'Apply' if apply else 'Dry run'} ({len(changes)} changes)")
        for row, label, key, value in plan:
            print(f"{label}.{key}: {getattr(row, key)} -> {value}")
        if apply and changes:
            if new_row:
                db.add(footer)
            for row, _, key, value in changes:
                setattr(row, key, value)
            db.commit()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, help="Existing site slug")
    parser.add_argument("--apply", action="store_true", help="Write the listed changes")
    args = parser.parse_args(argv)
    try:
        preserve(args.site, args.apply)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
