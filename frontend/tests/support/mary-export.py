"""Build the complete publish artifact from local fixture inputs in a disposable frontend."""
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

from app.schemas.export import (
    ExportBuildSettings,
    ExportPreflightResult,
    ExportPreflightSummary,
)
from app.services.export import builder, repo, snapshot
from app.services.export.media import iter_media_urls


class Calendar(datetime):
    @classmethod
    def now(cls, tz=None):
        instant = cls(2000, 1, 1, tzinfo=UTC)
        return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)


def build(temp, fixture):
    own = fixture / 'site.json'
    if own.is_file():
        # Another approved site: its real settings, header and footer (DES-ORG-5).
        site = json.loads(own.read_bytes())
        data = {'site_config': site['site'], 'site_profile': {}, 'header_nav': site['header'], 'footer': site['footer'],
                'pages': [p for p in site['pages'] if p['published']], 'media': site['media'], 'redirects': []}
    else:
        mary = json.loads((fixture / 'cms-live.json').read_bytes())
        mary['site']['identity']['page_design'] = 'picture_first'
        data = {'site_config': mary['site'], 'site_profile': {}, 'header_nav': {}, 'footer': {'show_site_name': True},
                'pages': [p for p in mary['pages'] if p['published']], 'media': mary['media'], 'redirects': []}
    settings = ExportBuildSettings(public_site_url='https://static.example', base_path='/folio')
    workspace = temp / 'publish'
    snapshot_dir, public = workspace / 'snapshot', workspace / 'public'
    run_id = 'mary-fingerprint' if fixture.name == 'mary' else f'{fixture.name}-fingerprint'
    with patch.object(snapshot, 'datetime', Calendar):
        snapshot.write_export_snapshot_files(snapshot=data, snapshot_dir=snapshot_dir, run_id=run_id,
            settings=settings, preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()))
    # Sites without picture files in their fixture borrow Mary's first picture for every image.
    fallback = min(fixture.glob('*.webp'), default=None) or min((fixture.parent / 'mary').glob('*.webp'))
    required = {'README.md', 'export-manifest.json', '.nojekyll'}
    for url in iter_media_urls(data):
        path = urlsplit(url).path
        assert path.startswith('/media/') and '..' not in Path(path).parts
        required.add(path.lstrip('/'))
        target = public / path.lstrip('/')
        target.parent.mkdir(parents=True, exist_ok=True)
        image = fixture / target.name
        shutil.copyfile(image if image.is_file() else fallback, target)

    front = temp / 'frontend'
    (front / 'mary.config.mjs').write_text("import config from './astro.config.mjs';\n"
        "export default {...config, vite:{...config.vite,cacheDir:process.env.VITE_CACHE_DIR}};\n")
    run = subprocess.run

    def run_build(argv, **kwargs):
        if argv[-1] == 'build':
            argv = [*argv, '--config', './mary.config.mjs']
        return run(argv, **kwargs)

    with patch.object(builder, 'FRONTEND_ROOT', front), patch.object(subprocess, 'run', run_build):
        builder.build_static_astro_export(snapshot_dir=snapshot_dir, public_dir=public, dist_dir=workspace / 'dist',
            workspace=workspace, public_site_url=settings.public_site_url, base_path=settings.base_path)
    with patch.object(repo, 'datetime', Calendar):
        artifact = repo.shape_static_export_repo(workspace=workspace, run_id=run_id)
    files = {p.relative_to(artifact).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in artifact.rglob('*') if p.is_file()}
    for address in json.loads((temp / 'pages.json').read_text())['requiredPaths']:
        required.add('404.html' if address == '/404.html' else (Path(address[1:]) / 'index.html').as_posix())
    report = {'files': files, 'missing': sorted(required - files.keys())}
    (temp / 'export.json').write_text(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:]))
