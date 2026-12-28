from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.cms_pages.errors import CmsPageError
from app.services.cms_pages.sections import add_page_section_db
from app.services.orion.section_builder.checks import checked_section
from tests.support.payloads.cms_pages import page_content, seed_page_row
from tests.support.payloads.section_builder import PIECE_PATH, answer


def _section() -> dict:
    return checked_section(answer(), section_id="sec_new", image_paths={PIECE_PATH})


def test_a_section_is_added_to_the_end_of_the_page(db: Session) -> None:
    seed_page_row(db, "/story", template="content", content_json=page_content("content"))
    with pytest.raises(CmsPageError, match='doesn.t draw layout slot_section.custom'):
        add_page_section_db(db, '/story', _section(), may_edit_layouts=True)
    drawable = {'id': 'sec_new', 'type': 'slot_section', 'layout': 'slot_section.text',
                'content': {'values': {'body': 'More of our story'}}}
    add_page_section_db(db, '/story', drawable, may_edit_layouts=True)
    page = db.execute(select(CmsPage).where(CmsPage.path == "/story")).scalar_one()
    assert page.content_json is not None
    assert page.content_json["sections"][-1]["id"] == "sec_new"


def test_adding_to_a_page_that_does_not_exist_is_refused(db: Session) -> None:
    with pytest.raises(CmsPageError, match="No page at /missing"):
        add_page_section_db(db, "/missing", _section(), may_edit_layouts=True)
