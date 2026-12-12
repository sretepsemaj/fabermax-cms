from __future__ import annotations

from hashlib import sha256

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.models import PictureFirstPageCopy
from app.schemas.picture_first_copies import CopyWrite, check_site_path
from app.utils.time import utc_now


def read_copy(db: Session, *, site_id: int, path: str) -> PictureFirstPageCopy | None:
    """Read only this tenant's address; refresh any identity-map entry after an upsert."""
    check_site_path(path)
    return db.scalar(
        select(PictureFirstPageCopy)
        .where(PictureFirstPageCopy.site_id == site_id, PictureFirstPageCopy.path == path)
        .execution_options(populate_existing=True)
    )


def save_copy(db: Session, *, site_id: int, path: str, html: str) -> PictureFirstPageCopy:
    """Atomic conditional upsert. Caller owns the transaction/commit.

    The unique key serializes competing writers; identical hashes execute no update
    (including no timestamp refresh). No delete/insert window can break readers.
    """
    CopyWrite(path=path, html=html)
    insert = pg_insert if db.get_bind().dialect.name == "postgresql" else sqlite_insert
    statement = insert(PictureFirstPageCopy).values(
        site_id=site_id, path=path, html=html,
        html_sha256=sha256(html.encode("utf-8")).hexdigest(), drawn_at=utc_now(),
    )
    db.execute(statement.on_conflict_do_update(
        index_elements=["site_id", "path"],
        set_={key: getattr(statement.excluded, key) for key in ("html", "html_sha256", "drawn_at")},
        where=PictureFirstPageCopy.html_sha256 != statement.excluded.html_sha256,
    ))
    row = read_copy(db, site_id=site_id, path=path)
    assert row is not None
    return row
