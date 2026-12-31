"""Exercise a current reader, mapper and CLI in an isolated backend process."""
import sys
from collections import Counter
from pathlib import Path

import pytest


def check(design, source):
    # Bootstrap the CLI as a real invocation would, before importing the mappers.
    from app.utils.scripts import import_squarespace as cli

    assert callable(cli.main)
    from sqlalchemy import select

    from app.core import config
    from app.db import SessionLocal, init_db
    from app.models import CmsPage, Media, SiteRedirect
    from app.services.menu.queries import get_menu_db
    from app.services.site_config.commands import ensure_site_config_row
    from app.services.site_import.apply.picture_first import build_picture_first_spec
    from app.services.site_import.saved import SavedFetcher
    from app.services.site_import.squarespace.reader import read_squarespace_site
    from app.services.sites.commands import create_site
    from app.services.sites.context import use_site
    from tests.support.helpers.site_import import BASE
    from tests.support.helpers.site_import_picture_first import (
        GALLERIES,
        NAV,
        PictureFirstFetcher,
        page_values,
        picture_first_source,
        save_picture_first_source,
    )
    from tests.support.helpers.site_import_saved import deny_network, snapshot

    bodies, assets, definitions = picture_first_source()
    saved = Path.cwd().parent / 'source'
    save_picture_first_source(saved, bodies, assets)
    before = snapshot(saved)
    network = PictureFirstFetcher(overrides=bodies)
    with pytest.MonkeyPatch.context() as mp:
        deny_network(mp)
        mp.setattr(cli, 'HttpFetcher', lambda *args, **kwargs: network)
        plan = read_squarespace_site(BASE, SavedFetcher(saved) if source == 'saved' else network, picture_first=True)
        assert plan.site_title == 'Synthetic Studio'
        assert plan.aliases['/slideshow'] == '/'
        assert [(n.href, n.text) for n in plan.navigation] == NAV
        home = next(p for p in plan.pages if p.path == '/')
        assert [b.source_data for b in home.blocks if b.type == 'image'] == definitions['/']['items']
        spec = build_picture_first_spec(plan, contact_email='owner@studio.example')
        titles = {('/portfolios' + path if path in GALLERIES else path): d['title']
                  for path, d in definitions.items() if path != '/slideshow'}
        assert {p.path: p.title for p in spec.pages} == titles
        assert all(p.recipe_source_url == '' for p in spec.pages)
        assert {m.image_url for m in spec.media} <= assets
        init_db()
        with SessionLocal() as db:
            site = create_site(db, name='Synthetic Studio')
            with use_site(site.id):
                cfg = ensure_site_config_row(db)
                # A page design value stored before DES-ONE-5; the import's settings save drops it.
                cfg.identity_json = {**cfg.identity_json, 'page_design': design}
                db.commit()
                args = ['--saved', str(saved)] if source == 'saved' else ['--from', BASE]
                assert cli.main(['--site', site.slug, '--apply', '--contact-email', 'owner@studio.example', *args]) == 0
                db.expire_all()
                assert snapshot(saved) == before
                assert 'page_design' not in cfg.identity_json
                assert cfg.seo_defaults_json['title'] == 'Synthetic Studio'
                assert [(p.path, p.label) for p in get_menu_db(db).items] == NAV
                pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))}
                assert {path: p.title for path, p in pages.items() if p.published} == titles
                assert not any((p.content_json or {}).get('opens_as') == 'grid' for p in pages.values())
                home_content = pages['/'].content_json
                assert home_content and home_content['sections'][0]['layout'] == 'slot_section.gallery_strip'
                media = list(db.scalars(select(Media).where(Media.site_id == site.id)))
                assert Counter((m.media_role, m.title) for m in media) == Counter((m.media_role, m.title) for m in spec.media)
                for m in media:
                    assert (m.width or 0) > 0 and (m.height or 0) > 0 and m.status == 'published'
                    assert (config.MEDIA_DIR / m.file_path.removeprefix('/media/')).read_bytes()[:4] == b'RIFF'
                photos = page_values(pages['/'])[0]['photos']
                images = {m.file_path: m.title for m in media}
                assert [images[p['photo']['path']] for p in photos] == [f'Home view {i}' for i in range(1, 9)]
                redirects = {r.from_path: r.to_path for r in db.scalars(select(SiteRedirect).where(SiteRedirect.site_id == site.id))}
                assert redirects['/slideshow'] == '/'
                assert all(redirects[path] == '/portfolios' + path for path in GALLERIES)


if __name__ == '__main__':
    check(*sys.argv[1:])
