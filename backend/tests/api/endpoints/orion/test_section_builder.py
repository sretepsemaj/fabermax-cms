from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.support.payloads.section_builder import (
    PIECE_PATH,
    answer,
    model_result,
    seed_piece,
)

URL = "/api/orion/v1/section-builder/build"
CALL = "app.services.orion.section_builder.service.run_orion_json_model"


def _body(**changes: object) -> dict:
    return {"request": "the necklace beside its story", "copy_text": "Dyed by hand.", "image_paths": [PIECE_PATH]} | changes


def test_post_section_build_returns_the_section_without_saving_it(operator_client: TestClient, db: Session) -> None:
    seed_piece(db)
    with patch(CALL, return_value=model_result(answer())):
        res = operator_client.post(URL, json=_body())
    data = res.json()["data"]
    assert res.status_code == 200, res.text
    assert (data["status"], data["section"]["type"], data["input_tokens"]) == ("built", "slot_section", 100)


def test_post_section_build_is_for_operators_only(admin_client: TestClient, db: Session) -> None:
    seed_piece(db)
    with patch(CALL) as call:
        res = admin_client.post(URL, json=_body())
    assert (res.status_code, res.json()["error"]["code"]) == (403, "ORION_SECTION_BUILDER_OPERATOR_ONLY")
    call.assert_not_called()


def test_post_section_build_requires_login(client: TestClient) -> None:
    assert client.post(URL, json=_body()).status_code == 401


def test_post_section_build_refuses_an_image_from_outside_the_site(operator_client: TestClient) -> None:
    with patch(CALL) as call:
        res = operator_client.post(URL, json=_body(image_paths=["/media/images/elsewhere.webp"]))
    assert (res.status_code, res.json()["error"]["code"]) == (422, "ORION_SECTION_BUILDER_UNKNOWN_IMAGE")
    call.assert_not_called()


def test_post_section_build_passes_the_section_being_changed(operator_client: TestClient, db: Session) -> None:
    seed_piece(db)
    current = {"source": "<section></section>", "css": "", "values": {}}
    with patch(CALL, return_value=model_result(answer())) as call:
        operator_client.post(URL, json=_body(current=current))
    assert call.call_args.kwargs["model_input"]["task"] == "change_section"


def test_post_section_build_rejects_unknown_fields(operator_client: TestClient) -> None:
    assert operator_client.post(URL, json=_body(model="gpt-cheap")).status_code == 422
