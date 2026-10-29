from __future__ import annotations

from unittest.mock import patch

import pytest
from sqlalchemy.orm import Session

from app.services.orion.section_builder import (
    SectionRequest,
    UnknownImage,
    build_section,
)
from tests.support.payloads.section_builder import answer, model_result, seed_piece

CALL = "app.services.orion.section_builder.service.run_orion_json_model"


def _request() -> SectionRequest:
    return SectionRequest(request="the necklace beside its story", copy="Dyed by hand.", image_keys=["blue-tagua"])


def test_a_good_answer_is_built_in_one_call(db: Session) -> None:
    seed_piece(db)
    with patch(CALL, return_value=model_result(answer())) as call:
        build = build_section(db, _request())
    assert build.status == "built"
    assert build.section is not None and build.section["type"] == "slot_section"
    assert call.call_count == 1


def test_a_refused_answer_is_tried_again_with_the_reason(db: Session) -> None:
    seed_piece(db)
    bad = answer(css=".story { color: red; }")
    with patch(CALL, side_effect=[model_result(bad), model_result(answer())]) as call:
        build = build_section(db, _request())
    second_input = call.call_args_list[1].kwargs["model_input"]
    assert build.status == "built"
    assert "theme color" in second_input["previous_attempt"]["refused_because"]


def test_two_refusals_give_up_without_a_section(db: Session) -> None:
    seed_piece(db)
    bad = model_result(answer(source="<section><b></b></section>"))
    with patch(CALL, side_effect=[bad, bad]):
        build = build_section(db, _request())
    assert (build.status, build.section, build.attempts) == ("refused", None, 2)


def test_tokens_are_added_up_across_attempts(db: Session) -> None:
    seed_piece(db)
    bad = answer(css=".story { color: red; }")
    with patch(CALL, side_effect=[model_result(bad, tokens=100), model_result(answer(), tokens=300)]):
        build = build_section(db, _request())
    assert (build.input_tokens, build.output_tokens, build.cached_tokens) == (400, 200, 20)


def test_a_model_that_is_off_reports_unavailable(db: Session) -> None:
    seed_piece(db)
    with patch(CALL, return_value=model_result(None, status="disabled")):
        build = build_section(db, _request())
    assert (build.status, build.attempts) == ("unavailable", 1)


def test_an_image_key_that_is_not_in_the_media_is_refused_before_any_call(db: Session) -> None:
    with patch(CALL) as call, pytest.raises(UnknownImage):
        build_section(db, _request())
    call.assert_not_called()
