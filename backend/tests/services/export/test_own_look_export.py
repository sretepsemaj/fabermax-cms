"""DES-LOOK-1..3: production exporter owns local font staging, offline under /folio."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from app.schemas.export import (
    ExportBuildSettings,
    ExportPreflightResult,
    ExportPreflightSummary,
)
from app.services.export import builder
from app.services.export.snapshot import write_export_snapshot_files
from tests.services.export.picture_first_fixture import snapshot, write_snapshot


@pytest.mark.parametrize('look', ['absent', 'picture_first', 'obsolete', None, 'own'])
def test_only_own_look_requires_font_assets(tmp_path, monkeypatch, look):
    data = snapshot()
    if look != 'absent':
        data['site_config']['identity']['look'] = look
    write_snapshot(data, tmp_path / 'snapshot')
    # A default export's source installation does not need the new font package.
    # Own Look, however, must fail closed rather than publish missing local fonts.
    frontend = tmp_path / 'frontend'
    monkeypatch.setattr(builder, 'FRONTEND_ROOT', frontend)
    calls = []
    monkeypatch.setattr(builder, 'check_picture_first', lambda **kwargs: calls.append('check'))
    monkeypatch.setattr(builder, '_run_static_build', lambda **kwargs: calls.append('build'))

    def source(workspace):
        path = workspace / 'source'
        (path / 'pages').mkdir(parents=True)
        return path

    monkeypatch.setattr(builder, 'prepare_static_export_src', source)

    def build():
        builder.build_static_astro_export(snapshot_dir=tmp_path / 'snapshot', public_dir=tmp_path / 'public',
                                         dist_dir=tmp_path / 'dist', workspace=tmp_path,
                                         public_site_url='https://look.test', base_path='/folio')

    if look == 'own':
        with pytest.raises(FileNotFoundError):
            build()
        assert calls == []
        assert not (tmp_path / 'dist').exists()
        assert not (tmp_path / 'repo').exists()
    else:
        build()
        assert calls == ['check', 'build']
        assert not (tmp_path / 'public/fonts').exists()


def test_production_own_look_export_stages_original_fonts(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[4]
    frontend = tmp_path / 'frontend'
    shutil.copytree(root / 'frontend', frontend)
    fixture = frontend / 'tests/designs/picture-first/look-fixture.mjs'
    raw = json.loads(subprocess.run(
        ['node', '--input-type=module', '-e',
         f'import {{lookFixture}} from {json.dumps(fixture.as_uri())}; console.log(JSON.stringify(lookFixture("stacked-centered")));'],
        check=True, capture_output=True, text=True, timeout=20,
    ).stdout)
    raw['site']['seo_defaults'] = {'title': 'quiet studio', 'description': 'Synthetic studies.'}
    snapshot = {'site_config': raw['site'], 'site_profile': {}, 'header_nav': raw['header'],
                'footer': {'show_site_name': True}, 'pages': raw['pages'], 'media': raw['media'], 'redirects': []}
    write_export_snapshot_files(snapshot=snapshot, snapshot_dir=tmp_path / 'snapshot', run_id='synthetic-look',
                                settings=ExportBuildSettings(public_site_url='https://look.test', base_path='/folio'),
                                preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()))
    public = tmp_path / 'public'
    for image in raw['media']:
        path = public / image['file_path'].lstrip('/')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"><rect width="120" height="80" fill="teal"/></svg>')
    # Deliberately no font copying here. That is production builder responsibility.
    (tmp_path / 'home').mkdir()
    (frontend / 'look.config.mjs').write_text("import config from './astro.config.mjs';export default {...config,vite:{...config.vite,cacheDir:process.env.VITE_CACHE_DIR}};")
    environment = {**os.environ, 'ASTRO_TELEMETRY_DISABLED': '1', 'HOME': str(tmp_path / 'home'),
                   'VITE_CACHE_DIR': str(tmp_path / 'vite')}
    actual_run = subprocess.run

    def run(argv, **kwargs):
        if 'build' in argv:
            argv = ['node', '/node_modules/astro/astro.js', 'build', '--config', './look.config.mjs']
        kwargs['env'] = {**environment, **kwargs.get('env', {})}
        kwargs['timeout'] = min(kwargs.get('timeout', 180), 180)
        return actual_run(argv, **kwargs)

    monkeypatch.setattr(builder, 'FRONTEND_ROOT', frontend)
    monkeypatch.setattr(builder.subprocess, 'run', run)
    builder.build_static_astro_export(snapshot_dir=tmp_path / 'snapshot', public_dir=public,
                                     dist_dir=tmp_path / 'dist', workspace=tmp_path,
                                     public_site_url='https://look.test', base_path='/folio')
    catalogue = json.loads((frontend / 'src/designs/picture-first/fonts.json').read_text())
    for font in catalogue:
        if not font.get('faces'):
            continue
        for path in [font['license'], *(face['path'] for face in font['faces'])]:
            assert (tmp_path / 'dist' / path.lstrip('/')).read_bytes() == (frontend / 'public' / path.lstrip('/')).read_bytes()
    run(['node', str(frontend / 'tests/features/export/own-look-browser.mjs'), str(tmp_path / 'dist')], check=True)
