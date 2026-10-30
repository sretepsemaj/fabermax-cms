from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

from tests.support.payloads.interpreter import page_answer, page_sections
from tests.support.payloads.section_builder import model_result

URL = "/api/orion/v1/ask/page"
CALL = "app.services.orion.interpreter.service.run_orion_json_model"


def _body() -> dict:
    return {"request": "put the story first", "title": "Home", "path": "/", "sections": page_sections()}


def test_post_ask_page_returns_the_changed_sections_without_saving(operator_client: TestClient) -> None:
    with patch(CALL, return_value=model_result(page_answer())):
        res = operator_client.post(URL, json=_body())
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["status"] == "change"
    assert [section["id"] for section in data["sections"]] == ["sec_story", "sec_hero", "sec_cta"]


def test_post_ask_page_is_for_operators_only(admin_client: TestClient) -> None:
    with patch(CALL) as call:
        res = admin_client.post(URL, json=_body())
    assert (res.status_code, res.json()["error"]["code"]) == (403, "ORION_INTERPRETER_OPERATOR_ONLY")
    call.assert_not_called()


def test_post_ask_page_requires_login(client: TestClient) -> None:
    assert client.post(URL, json=_body()).status_code == 401
