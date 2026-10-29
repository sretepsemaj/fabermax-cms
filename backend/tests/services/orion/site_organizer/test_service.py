from __future__ import annotations

import copy
from unittest.mock import patch

import pytest

from app.cms.starters import STARTERS
from app.schemas.site_import import ImportPlan
from app.services.orion.site_organizer import organize_import
from app.services.site_import.apply.outline import CollectionTarget
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import (
    BASE,
    FixtureFetcher,
    with_press_page,
    with_second_collection,
)
from tests.support.payloads.section_builder import model_result
from tests.support.payloads.site_outline import OUTLINE

CALL = "app.services.orion.site_organizer.service.run_orion_json_model"
TARGET = CollectionTarget(key="jewelry", label="Jewelry")


@pytest.fixture(scope="module")
def plan() -> ImportPlan:
    return with_press_page(with_second_collection(read_squarespace_site(BASE, FixtureFetcher())))


def _organize(plan: ImportPlan):
    return organize_import(plan, STARTERS["maker_studio"], TARGET, site_name="Studio Example", contact_email=None)


def _without_press() -> dict:
    bad = copy.deepcopy(OUTLINE)
    bad["pages"][1]["from_pages"] = ["/about"]
    return bad


def test_a_good_outline_is_organized_in_one_call(plan: ImportPlan) -> None:
    with patch(CALL, return_value=model_result(OUTLINE)) as call:
        organized = _organize(plan)
    assert organized.status == "organized" and organized.spec is not None
    assert call.call_count == 1


def test_a_refused_outline_is_tried_again_with_the_reason(plan: ImportPlan) -> None:
    with patch(CALL, side_effect=[model_result(_without_press()), model_result(OUTLINE)]) as call:
        organized = _organize(plan)
    second_input = call.call_args_list[1].kwargs["model_input"]
    assert organized.status == "organized"
    assert "/selected-press" in second_input["previous_attempt"]["refused_because"]


def test_three_refusals_give_up_and_keep_the_last_answer(plan: ImportPlan) -> None:
    bad = model_result(_without_press())
    with patch(CALL, side_effect=[bad, bad, bad]):
        organized = _organize(plan)
    assert (organized.status, organized.spec, organized.attempts) == ("refused", None, 3)
    assert organized.outline is not None


def test_a_model_that_is_off_reports_unavailable(plan: ImportPlan) -> None:
    with patch(CALL, return_value=model_result(None, status="disabled")):
        organized = _organize(plan)
    assert organized.status == "unavailable"


def test_every_problem_is_sent_back_at_once(plan: ImportPlan) -> None:
    bad = copy.deepcopy(OUTLINE)
    bad["pages"][1]["sections"][0]["variant"] = "sideways"
    bad["pages"][2]["sections"][0]["template"] = "carousel"
    with patch(CALL, side_effect=[model_result(bad), model_result(OUTLINE)]) as call:
        _organize(plan)
    reason = call.call_args_list[1].kwargs["model_input"]["previous_attempt"]["refused_because"]
    assert "no look 'sideways'" in reason and "no template 'carousel'" in reason
