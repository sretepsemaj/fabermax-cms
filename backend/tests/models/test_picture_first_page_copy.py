import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.services.picture_first_copies import save_copy
from app.services.sites.queries import get_default_site


def test_unique_key_and_site_delete_cascade(db):
    site_id = get_default_site(db).id
    save_copy(db, site_id=site_id, path="/", html="Home")
    db.commit()
    with pytest.raises(IntegrityError):
        db.execute(text("INSERT INTO picture_first_page_copies SELECT * FROM picture_first_page_copies"))
    db.rollback()
    db.execute(text("DELETE FROM sites WHERE id=:site"), {"site": site_id})
    db.commit()
    assert db.execute(text("SELECT count(*) FROM picture_first_page_copies")).scalar_one() == 0
