"""Subprocess worker: ordinary Python imports from candidate or restored-base backend.

Only disposable DATA_DIR/DB_PATH are supplied by the parent test. No provider/network.
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path


def run(mode: str, source_mode: str, output: Path, side: str) -> None:
    # Match the real entrypoint's bootstrap on BOTH sides before importing mappers.
    from app.utils.scripts import import_squarespace as cli

    assert callable(cli.main)
    import pytest
    from sqlalchemy import select

    from app.core import config
    from app.db import SessionLocal, init_db
    from app.models import CmsPage, Media, SiteConfig, SiteRedirect
    from app.services.menu.queries import get_menu_db
    from app.services.site_config.commands import ensure_site_config_row
    from app.services.site_import.apply.mapping import build_apply_spec
    from app.services.site_import.apply.picture_first import build_picture_first_spec
    from app.services.site_import.squarespace.reader import read_squarespace_site
    from app.services.sites.commands import create_site
    from app.services.sites.context import use_site
    from tests.support.helpers.site_import import (
        _PAGES,
        BASE,
        SQUARESPACE,
        FixtureFetcher,
    )
    from tests.support.helpers.site_import_picture_first import (
        PictureFirstFetcher,
        picture_first_source,
        save_picture_first_source,
    )
    from tests.support.helpers.site_import_saved import deny_network, snapshot

    monkeypatch = pytest.MonkeyPatch()
    deny_network(monkeypatch)
    bodies, assets, _ = picture_first_source()
    fetcher = PictureFirstFetcher(overrides=bodies)
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **kw: fetcher)
    # Keep the independent comparison of the old reader and mapper, but a
    # historical identity now persists the *Picture First* import result.
    if mode == 'classic':
        legacy = FixtureFetcher(overrides={path: (SQUARESPACE / name).read_text() for path, name in _PAGES.items()})
        plan = read_squarespace_site(BASE, legacy)
        spec = build_apply_spec(plan, site_name='Synthetic Studio', contact_email='owner@studio.example')
    else:
        plan = read_squarespace_site(BASE, fetcher, picture_first=True)
        spec = build_picture_first_spec(plan, contact_email='owner@studio.example')
    saved = output.parent / "source"
    save_picture_first_source(saved, bodies, assets)
    source_before = snapshot(saved)
    init_db()
    with SessionLocal() as db:
        site = create_site(db, name="Synthetic Studio")
        with use_site(site.id):
            cfg = ensure_site_config_row(db)
            cfg.identity_json = {**cfg.identity_json, 'page_design': 'classic' if side == 'candidate' and mode == 'classic' else 'picture_first'}
            db.commit()
        args = ["--site", site.slug, "--apply", "--contact-email", "owner@studio.example"]
        args += ["--saved", str(saved)] if source_mode == "saved" else ["--from", BASE]
        assert cli.main(args) == 0
        assert snapshot(saved) == source_before
        db.expire_all()
        pages = list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id).order_by(CmsPage.path)))
        media = list(db.scalars(select(Media).where(Media.site_id == site.id)))
        paths = {p.id: p.path for p in pages}
        replacements = {site.public_id: "SITE"}
        media_values = []
        acquired = {}
        for m in media:
            raw = (config.MEDIA_DIR / m.file_path.removeprefix("/media/")).read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            # Equal bytes may be reused in distinct pieces: combine content and stable role/order.
            identity = f"{digest}:{m.media_role}:{m.collection}:{m.category}:{m.sort_order}:{m.title}"
            acquired[identity] = raw.hex()
            replacements[m.file_path] = "IMAGE:" + identity
            if m.thumb_path:
                replacements[m.thumb_path] = "THUMB:" + identity
            replacements[m.file_key] = "KEY:" + identity
            if m.collection and m.category:
                replacements[f"/{m.collection}/{m.category}/{m.slug}"] = "PIECE:" + identity
            values = {c.name: getattr(m, c.name) for c in Media.__table__.columns
                      if c.name not in {"id", "site_id", "created_at", "updated_at", "file_key", "file_path", "thumb_path", "slug"}}
            media_values.append({"identity": identity, "values": values})
        def normal(value):
            if isinstance(value, dict):
                return {k: normal(v) for k, v in value.items()}
            if isinstance(value, list):
                return [normal(v) for v in value]
            if isinstance(value, str):
                for old, new in sorted(replacements.items(), key=lambda pair: -len(pair[0])):
                    value = value.replace(old, new)
            return value
        page_values = []
        for page in pages:
            values = {c.name: getattr(page, c.name) for c in CmsPage.__table__.columns
                      if c.name not in {"id", "site_id", "created_at", "updated_at"}}
            values["nav_parent_id"] = paths.get(page.nav_parent_id) if page.nav_parent_id else None
            page_values.append(normal(values))
        redirects = [(r.from_path, normal(r.to_path)) for r in db.scalars(select(SiteRedirect).where(SiteRedirect.site_id == site.id).order_by(SiteRedirect.from_path))]
        with use_site(site.id):
            menu = get_menu_db(db).model_dump(mode="json")
        def menu_ids(value):
            if isinstance(value, dict):
                return {k: (paths.get(v) if k in {"id", "page_id", "parent_id"} else menu_ids(v)) for k, v in value.items()}
            if isinstance(value, list):
                return [menu_ids(v) for v in value]
            return value
        cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
        assert cfg is not None
        settings = {"identity": cfg.identity_json, "theme": cfg.theme_json, "seo_defaults": cfg.seo_defaults_json}
        # Only explicit presentation settings are authorized PF differences; compare everything else.
        settings['identity'] = {k: v for k, v in settings['identity'].items() if k not in {'look', 'site_name', 'logo_media_key', 'logo_alt_text'}}
        settings['theme'] = {k: v for k, v in settings['theme'].items() if k != 'fonts'}
        settings['theme']['colors'] = {k: v for k, v in settings['theme']['colors'].items() if k != 'palette'}
        mapped = asdict(spec)
        if side == 'candidate':
            # This private recipe metadata did not exist in the frozen mapper. Check
            # it against the input, then compare every original field as before.
            sources = {p.path: p.source_url for p in [*plan.collections, *plan.pages]}
            for page in mapped['pages']:
                expected = sources[page['path']] if mode == 'classic' and page['template'] == 'media' else ''
                assert page.pop('recipe_source_url') == expected
        output.write_text(json.dumps({"plan": plan.model_dump(mode="json"), "spec": mapped, "pages": page_values,
                                      "media": sorted(media_values, key=lambda value: value["identity"]), "acquired_image_bytes": acquired,
                                      "source_image_bytes": {url: fetcher.get_file(url)[0].hex() for url in sorted(assets)},
                                      "redirects": redirects, "menu": normal(menu_ids(menu)), "settings": settings}, sort_keys=True, default=str))
    monkeypatch.undo()


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4])
