"""Seed a disposable copy, invoke the operator's command, and reload drawing inputs."""
import json
import subprocess
import sys
from pathlib import Path

from sqlalchemy import select

from app.db import Base, SessionLocal, engine
from app.schemas.footer import FooterReplace
from app.services.footer._serializers import serialize_footer
from app.models import CmsPage, FooterSettings, HeaderNavSettings, Site, SiteConfig
from app.schemas.header_nav import HeaderNavReplace

source, result, backend = map(Path, sys.argv[1:])
d = json.loads(source.read_text())
Base.metadata.create_all(engine)
with SessionLocal.begin() as db:
    db.add(Site(id=1, public_id='00000000-0000-0000-0000-000000000001', slug='studio', name='Studio'))
    db.add(SiteConfig(site_id=1, identity_json=d['site']['identity'], theme_json=d['site'].get('theme', {}), seo_defaults_json={}))
    db.add(HeaderNavSettings(site_id=1, **HeaderNavReplace.model_validate(d.get('header', {})).model_dump()))
    saved = FooterReplace.model_validate(d.get('footer', {})).model_dump()
    db.add(FooterSettings(site_id=1, content_json=saved.pop('content'), **saved))
    for p in d['pages']:
        cols = {k:p.get(k) for k in ('id','path','title','template','nav_label','nav_order','nav_parent_id','show_in_nav','published','seo_title','seo_description')}
        db.add(CmsPage(**cols, site_id=1, content_json=p['content'], show_children_as_dropdown=p.get('show_children_as_dropdown', True)))
engine.dispose()
subprocess.run([sys.executable, str(backend/'app/utils/scripts/keep_picture_first_look.py'), '--site', 'studio', '--apply'], timeout=20, check=True)
with SessionLocal() as db:
    d['footer'] = serialize_footer(db.scalar(select(FooterSettings))).model_dump(mode='json')
    d['header'] = HeaderNavReplace.model_validate(db.scalar(select(HeaderNavSettings)), from_attributes=True).model_dump()
    for p in d['pages']:
        row = db.get(CmsPage, p['id'])
        for key in (*cols, 'show_children_as_dropdown'):
            if key in p or key == 'show_children_as_dropdown':
                p[key] = getattr(row, key)
        p['content'] = row.content_json
result.write_text(json.dumps(d))
