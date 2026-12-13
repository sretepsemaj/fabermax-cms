from concurrent.futures import ThreadPoolExecutor
from datetime import UTC
from hashlib import sha256

from sqlalchemy import event

from app.db import SessionLocal, engine
from app.services.picture_first_copies import read_copy, save_copy
from app.services.sites.queries import get_default_site


def test_save_read_replace_and_unchanged_hash_does_not_update(db):
    site_id = get_default_site(db).id
    assert read_copy(db, site_id=site_id, path="/about") is None
    row = save_copy(db, site_id=site_id, path="/about", html="<p>café</p>")
    db.commit()
    assert row.html_sha256 == sha256(row.html.encode()).hexdigest()
    assert row.drawn_at.tzinfo == UTC
    stamp = row.drawn_at
    # A DB trigger observes actual changes, not just unchanged field values.
    if engine.dialect.name == "sqlite":
        from sqlalchemy import text
        db.execute(text("CREATE TABLE copy_audit (writes INTEGER)"))
        db.execute(text("CREATE TRIGGER copy_audit_update AFTER UPDATE ON picture_first_page_copies BEGIN INSERT INTO copy_audit VALUES (1); END"))
        db.commit()
    save_copy(db, site_id=site_id, path="/about", html=row.html)
    db.commit()
    assert row.drawn_at == stamp
    if engine.dialect.name == "sqlite":
        assert db.execute(text("SELECT count(*) FROM copy_audit")).scalar_one() == 0
    new = save_copy(db, site_id=site_id, path="/about", html="<p>Changed</p>")
    db.commit()
    assert new.html == "<p>Changed</p>"
    assert new.html_sha256 == sha256(new.html.encode()).hexdigest()
    with SessionLocal() as restarted:
        stored = read_copy(restarted, site_id=site_id, path="/about")
        assert stored is not None and stored.html == new.html


def test_concurrent_upserts_and_reads_are_atomic_and_scoped(db, sites):
    site_id = sites.landing.site.id
    other_id = sites.customer.site.id

    def write(i):
        with SessionLocal() as session:
            row = save_copy(session, site_id=site_id, path="/", html=f"<p>{i % 2}</p>")
            session.commit()
            assert row.html_sha256 == sha256(row.html.encode()).hexdigest()

    with ThreadPoolExecutor(max_workers=4) as workers:
        list(workers.map(write, range(12)))
    assert read_copy(db, site_id=other_id, path="/") is None
    assert read_copy(db, site_id=site_id, path="/elsewhere") is None
    statements = []

    def record(_conn, _cursor, statement, _parameters, _context, _many):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        assert read_copy(db, site_id=site_id, path="/") is not None
    finally:
        event.remove(engine, "before_cursor_execute", record)
    assert any("site_id" in statement and "path" in statement for statement in statements)
