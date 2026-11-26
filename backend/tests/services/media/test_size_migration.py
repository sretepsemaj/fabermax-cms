"""Exercise the generated revision against existing picture data in a throwaway DB."""
import os
import subprocess
import sys

from sqlalchemy import inspect

from app.models import Media
from tests.services.media.test_piece_details import BACKEND, _piece, _site


def test_existing_details_survive_size_migration(db):
    site = _site(db, 'migration-proof')
    ident = _piece(db, site, 'old', 'Unchanged Title')
    db.commit()
    db.close()
    for revision in ['0017', 'head']:
        subprocess.run(
            [sys.executable, '-m', 'alembic', 'downgrade' if revision == '0017' else 'upgrade', revision],
            cwd=BACKEND, env=dict(os.environ), check=True, timeout=60,
        )
    column = next(c for c in inspect(db.get_bind()).get_columns('media') if c['name'] == 'size')
    assert column['nullable'] and column['type'].length == 64
    row = db.get(Media, ident)
    assert row is not None
    assert row.size is None
    assert (row.title, row.price, row.materials_json, row.description) == (
        'Unchanged Title', 'old-price-old', ['old-medium-old', 'second old medium'], 'old-notes-old',
    )
