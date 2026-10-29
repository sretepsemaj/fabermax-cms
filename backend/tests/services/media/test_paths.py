from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.media._paths import ensure_unique_slug_db
from tests.support.payloads.section_builder import seed_piece


def test_a_slug_in_use_gets_a_number(db: Session) -> None:
    piece = seed_piece(db, key="blue-tagua")
    assert ensure_unique_slug_db(db, piece.collection, piece.category, "blue tagua") == "blue-tagua-2"


def test_a_deleted_items_slug_is_free_again(db: Session) -> None:
    piece = seed_piece(db, key="blue-tagua")
    piece.is_deleted = True
    db.commit()
    assert ensure_unique_slug_db(db, piece.collection, piece.category, "blue tagua") == "blue-tagua"
