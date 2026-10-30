from __future__ import annotations

from unittest.mock import patch

import pytest
from sqlalchemy.orm import Session

from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages.commands import create_admin_page_db
from app.services.orion.help import answer_help
from tests.support.payloads.section_builder import model_result

CALL = "app.services.orion.help.service.run_orion_json_model"


@pytest.fixture
def contact_id(db: Session) -> int:
    page = create_admin_page_db(db, CmsPageCreate.model_validate({"title": "Contact", "path": "/contact", "template": "contact"}))
    return int(page["id"])


def _reply(**fields: str) -> dict:
    return {"kind": "answer", "answer": "Here is how.", "screen": "", "page_path": "", "request": ""} | fields


def test_a_change_to_a_page_opens_it_with_the_request_in_ask_orion(db: Session, contact_id: int) -> None:
    reply = _reply(kind="change_page", answer="Ask Orion can do that.", page_path="/contact", request='Remove "using the form below"')
    with patch(CALL, return_value=model_result(reply)):
        answer = answer_help(db, 'remove "using the form below" on contact', pathname="/admin", can_ask_orion=True)
    assert answer.action == "ask_orion" and answer.action_label == "Open Contact with Ask Orion"
    assert answer.href == f"/admin/pages/{contact_id}?ask=Remove%20%22using%20the%20form%20below%22"


def test_without_ask_orion_the_button_just_opens_the_page(db: Session, contact_id: int) -> None:
    reply = _reply(kind="change_page", page_path="/contact", request="Shorter intro")
    with patch(CALL, return_value=model_result(reply)):
        answer = answer_help(db, "shorter intro on contact", pathname="/admin", can_ask_orion=False)
    assert (answer.action, answer.href) == ("open", f"/admin/pages/{contact_id}")


def test_a_page_that_does_not_exist_gets_no_button(db: Session) -> None:
    with patch(CALL, return_value=model_result(_reply(kind="change_page", page_path="/shop", request="x"))):
        answer = answer_help(db, "change the shop", pathname="/admin", can_ask_orion=True)
    assert answer.href is None


def test_a_question_can_point_to_a_screen(db: Session) -> None:
    with patch(CALL, return_value=model_result(_reply(screen="site_settings"))):
        answer = answer_help(db, "how do I change the colors", pathname="/admin/pages", can_ask_orion=True)
    assert (answer.action_label, answer.href) == ("Open Site settings", "/admin/site")


def test_no_button_to_the_screen_already_open(db: Session, contact_id: int) -> None:
    with patch(CALL, return_value=model_result(_reply(screen="pages"))):
        answer = answer_help(db, "what is a look", pathname=f"/admin/pages/{contact_id}", can_ask_orion=True)
    assert answer.href is None


def test_the_page_being_edited_is_sent_as_where_they_are(db: Session, contact_id: int) -> None:
    with patch(CALL, return_value=model_result(_reply())) as call:
        answer_help(db, "change this page", pathname=f"/admin/pages/{contact_id}", can_ask_orion=True)
    assert call.call_args.kwargs["model_input"]["where"]["page"] == {"title": "Contact", "path": "/contact"}


def test_without_the_model_help_still_points_to_pages(db: Session) -> None:
    with patch(CALL, return_value=model_result(None, status="disabled")):
        answer = answer_help(db, "help", pathname="/admin", can_ask_orion=True)
    assert answer.href == "/admin/pages" and answer.model_status == "disabled"
