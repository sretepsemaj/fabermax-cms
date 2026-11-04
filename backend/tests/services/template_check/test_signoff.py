from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Media
from app.services.sites.context import active_site_id
from app.services.template_check.signoff import SignOff, picture_sizes_note


def test_an_item_passes_on_a_screen_with_no_problems() -> None:
    signoff = SignOff()
    signoff.add("order", "phone")

    assert signoff.passes("order", "phone") is True


def test_an_item_with_a_problem_fails_on_that_screen_only() -> None:
    signoff = SignOff()
    signoff.add("order", "phone")
    signoff.add("order", "laptop", "the words came first")

    assert (signoff.passes("order", "phone"), signoff.passes("order", "laptop")) == (True, False)


def test_an_item_nothing_needed_is_neither_passed_nor_failed() -> None:
    assert SignOff().passes("home", "phone") is None


def test_the_pictures_note_counts_those_under_2000_px(db: Session) -> None:
    site_id = active_site_id(db)
    for key, (width, height) in {"a": (1500, 998), "b": (1600, 2400)}.items():
        db.add(Media(file_key=key, file_path=f"/{key}.webp", width=width, height=height, site_id=site_id,
                             media_role="media_image", mime_type="image/webp", file_size=1))
    db.commit()

    assert picture_sizes_note(db).startswith("Pictures: 1 of 2 under 2000 px on the long side (the largest is 2400 px)")
