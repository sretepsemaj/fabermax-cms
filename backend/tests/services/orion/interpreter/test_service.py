from __future__ import annotations

from unittest.mock import patch

from sqlalchemy.orm import Session

from app.services.orion.interpreter import PageRequest, ask_about_page
from tests.support.payloads.interpreter import page_answer, page_sections
from tests.support.payloads.section_builder import model_result

CALL = "app.services.orion.interpreter.service.run_orion_json_model"


def _request() -> PageRequest:
    return PageRequest(request="put the story first, photo on the right", title="Home", path="/", sections=page_sections())


def test_a_change_comes_back_as_the_pages_new_sections(db: Session) -> None:
    with patch(CALL, return_value=model_result(page_answer())) as call:
        answer = ask_about_page(db, _request())
    assert answer.status == "change" and answer.sections is not None
    assert [section["id"] for section in answer.sections] == ["sec_story", "sec_hero", "sec_cta"]
    model_input = call.call_args.kwargs["model_input"]
    assert [section["ref"] for section in model_input["page"]["sections"]] == ["s1", "s2", "s3"]


def test_a_question_comes_back_without_sections(db: Session) -> None:
    question = page_answer(kind="question", question="Which pieces are new?", order=[], updates=[])
    with patch(CALL, return_value=model_result(question)):
        answer = ask_about_page(db, _request())
    assert (answer.status, answer.question, answer.sections) == ("question", "Which pieces are new?", None)


def test_a_refused_answer_is_tried_again_with_the_reasons(db: Session) -> None:
    bad = page_answer(order=["s1", "s9"])
    with patch(CALL, side_effect=[model_result(bad), model_result(page_answer())]) as call:
        answer = ask_about_page(db, _request())
    assert answer.status == "change" and answer.attempts == 2
    assert "s9" in call.call_args_list[1].kwargs["model_input"]["previous_attempt"]["refused_because"]


def test_long_text_is_shortened_in_what_orion_is_sent(db: Session) -> None:
    request = _request()
    request.sections[1]["content"]["values"]["story"] = "Tagua grows wild. " * 40
    with patch(CALL, return_value=model_result(page_answer())) as call:
        ask_about_page(db, request)
    story = call.call_args.kwargs["model_input"]["page"]["sections"][1]["values"]["story"]
    assert story.endswith("(720 characters)")


def test_a_request_for_another_screen_links_there(db: Session) -> None:
    elsewhere = page_answer(kind="elsewhere", summary="Colors are in Site settings.", screen="site_settings", order=[], updates=[])
    with patch(CALL, return_value=model_result(elsewhere)):
        answer = ask_about_page(db, PageRequest(request="make the buttons green", title="Home", path="/", sections=page_sections()))
    assert (answer.status, answer.link, answer.link_label, answer.sections) == ("elsewhere", "/admin/site", "Open Site settings", None)
