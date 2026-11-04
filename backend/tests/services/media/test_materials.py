from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Media
from app.services.media.materials import set_piece_materials_db
from app.services.sites.context import active_site_id


def _pieces(db: Session, *rows: tuple[str, list[str]]) -> list[Media]:
    site_id = active_site_id(db)
    made = [Media(file_key=f"p{at}", file_path=f"/p{at}.webp", site_id=site_id, media_role="media_image",
                  mime_type="image/webp", file_size=1, category=category, materials_json=materials)
            for at, (category, materials) in enumerate(rows)]
    db.add_all(made)
    db.commit()
    return made


def test_without_apply_nothing_is_written(db: Session) -> None:
    [piece] = _pieces(db, ("landscapes", []))

    change = set_piece_materials_db(db, ["Pastel"])

    assert (change.changed, piece.materials_json) == (1, [])


def test_pieces_without_a_medium_get_it(db: Session) -> None:
    [piece] = _pieces(db, ("landscapes", []))

    set_piece_materials_db(db, ["Pastel"], apply=True)

    assert piece.materials_json == ["Pastel"]


def test_a_medium_set_by_hand_is_kept(db: Session) -> None:
    [piece] = _pieces(db, ("giclees", ["Giclée print"]))

    change = set_piece_materials_db(db, ["Pastel"], apply=True)

    assert (change.kept, piece.materials_json) == (1, ["Giclée print"])


def test_a_category_changes_only_its_own_pieces(db: Session) -> None:
    giclee, pastel = _pieces(db, ("giclees", []), ("landscapes", []))

    set_piece_materials_db(db, ["Giclée print"], category="giclees", apply=True)

    assert (giclee.materials_json, pastel.materials_json) == (["Giclée print"], [])


def test_overwrite_changes_a_medium_already_set(db: Session) -> None:
    [piece] = _pieces(db, ("landscapes", ["Oil"]))

    set_piece_materials_db(db, ["Pastel"], overwrite=True, apply=True)

    assert piece.materials_json == ["Pastel"]
