import json

import pytest
from sqlalchemy import event

from app.services.media.squarespace_details import parse_details
from app.services.media.squarespace_recovery import recover_details_db
from tests.services.media.test_piece_details import _piece, _site, _state


@pytest.mark.parametrize('body', ['', '<p>&nbsp;</p><br />'])
def test_empty(body):
    assert parse_details(body) is None


def test_cleanup():
    assert parse_details('<p><b>PASTEL  ON PAPER</b><br>$&nbsp;4,600 - framed<br/>19 x 26 inches (image size)</p>') == {
        'size': '19 x 26 inches (image size)', 'price': '$ 4,600 - framed',
        'materials': ['PASTEL  ON PAPER'], 'description': '',
    }


def test_transaction_failure_rolls_back(db, tmp_path):
    site = _site(db, 'rollback')
    _piece(db, site, 'one', 'One')
    _piece(db, site, 'two', 'Two')
    db.commit()
    before = _state(db)
    (tmp_path / 'desert-landscapes-series.json').write_text(json.dumps({'items': [
        {'title': title, 'body': '<p>24&quot; X 20&quot;, $800, Giclee on Paper, Limited Edition of 65, Unframed</p>'}
        for title in ['One', 'Two']
    ]}))

    def fail(session, context):
        raise RuntimeError('injected after SQL flush')

    event.listen(db, 'after_flush', fail)
    try:
        with pytest.raises(RuntimeError, match='injected'):
            recover_details_db(db, 'rollback', tmp_path, apply=True)
    finally:
        event.remove(db, 'after_flush', fail)
    assert _state(db) == before


def test_unknown_site(db, tmp_path):
    with pytest.raises(ValueError, match='Unknown site'):
        recover_details_db(db, 'missing', tmp_path, apply=True)
