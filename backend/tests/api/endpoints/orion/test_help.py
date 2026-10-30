from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

from tests.support.payloads.section_builder import model_result

URL = "/api/orion/v1/help/answer"
CALL = "app.services.orion.help.service.run_orion_json_model"
REPLY = {"kind": "answer", "answer": "Site settings has the colors.", "screen": "site_settings", "page_path": "", "request": ""}


def test_post_help_answers_any_admin(admin_client: TestClient) -> None:
    with patch(CALL, return_value=model_result(REPLY)):
        res = admin_client.post(URL, json={"message": "how do I change the colors", "pathname": "/admin"})
    assert res.status_code == 200, res.text
    assert res.json()["data"] | {"model_status": ""} == {
        "answer": "Site settings has the colors.", "action_label": "Open Site settings", "href": "/admin/site",
        "action": "open", "model_status": ""}


def test_post_help_requires_login(client: TestClient) -> None:
    assert client.post(URL, json={"message": "hi"}).status_code == 401
