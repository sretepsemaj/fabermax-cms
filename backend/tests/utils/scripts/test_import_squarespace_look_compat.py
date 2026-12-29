"""Read, map and persist the same synthetic studio from a saved folder or fake fetcher."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize('design', ['picture_first', 'classic'])
@pytest.mark.parametrize('source', ['live', 'saved'])
def test_read_map_and_save_studio(tmp_path, design, source):
    backend = tmp_path / 'backend'
    for directory in ('app', 'tests'):
        shutil.copytree(BACKEND / directory, backend / directory, ignore=shutil.ignore_patterns('__pycache__'))
    (tmp_path / 'frontend').symlink_to(BACKEND.parent / 'frontend', target_is_directory=True)
    for directory in ('home', 'cache', 'data'):
        (tmp_path / directory).mkdir()
    db = str(tmp_path / 'data/test.db')
    env = {**os.environ, 'DATA_DIR': str(tmp_path / 'data'), 'DB_PATH': db, 'DATABASE_URL': 'sqlite:///' + db,
           'ENV': 'test', 'CMS_RUNTIME_LOG_DIR': str(tmp_path / 'logs'), 'CMS_TEST_DATABASE_URL': '',
           'PYTHONPATH': str(backend), 'PYTHONDONTWRITEBYTECODE': '1', 'ASTRO_TELEMETRY_DISABLED': '1',
           'HOME': str(tmp_path / 'home'), 'VITE_CACHE_DIR': str(tmp_path / 'cache')}
    subprocess.run([sys.executable, '-m', 'tests.support.helpers.import_look_compat', design, source],
                   cwd=backend, env=env, timeout=90, check=True)
