from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.site_profile import assert_site_profile_contract
from tests.support.payloads.site_profile import (
    SITE_PROFILE_UPDATE,
    SITE_PROFILE_UPDATE_RESULT,
)

URL = "/api/admin/v1/site-profile"
RESOURCE = "admin.site_profile"


def _get_site_profile(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


def test_get_site_profile_requires_admin(client: TestClient) -> None:
    res = client.get(URL)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_post_site_profile_requires_admin(client: TestClient) -> None:
    res = client.post(URL, json=SITE_PROFILE_UPDATE)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_get_site_profile_returns_defaults_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    site_profile = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_site_profile_contract(site_profile)
    assert site_profile["profile_key"] == "general_website"
    assert site_profile["localization"]["admin_locale"] == "en"


def test_post_site_profile_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json=SITE_PROFILE_UPDATE)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_site_profile_contract(site_profile)
    for key, expected in SITE_PROFILE_UPDATE_RESULT.items():
        assert site_profile[key] == expected, key


def test_post_site_profile_persists(admin_client: TestClient) -> None:
    admin_client.post(URL, json=SITE_PROFILE_UPDATE)

    site_profile = _get_site_profile(admin_client)

    for key, expected in SITE_PROFILE_UPDATE_RESULT.items():
        assert site_profile[key] == expected, key


def test_post_site_profile_without_localization_keeps_current_localization(
    admin_client: TestClient,
) -> None:
    admin_client.post(URL, json=SITE_PROFILE_UPDATE)
    payload = {key: value for key, value in SITE_PROFILE_UPDATE.items() if key != "localization"}

    res = admin_client.post(URL, json=payload)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert site_profile["localization"] == SITE_PROFILE_UPDATE["localization"]


def test_post_site_profile_maps_media_role_aliases_and_drops_unknown_roles(
    admin_client: TestClient,
) -> None:
    payload = {
        **SITE_PROFILE_UPDATE,
        "media_vocabulary": {"roles": ["hero", "not_a_role", "media_image", "gallery_image"], "collections": []},
    }

    res = admin_client.post(URL, json=payload)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert site_profile["media_vocabulary"]["roles"] == ["home_image", "media_image"]


def _with_type_key(admin_locale: str) -> dict[str, Any]:
    return {
        **SITE_PROFILE_UPDATE,
        "localization": {**SITE_PROFILE_UPDATE["localization"], "admin_locale": admin_locale},
        "metadata": {"site_profile_type_key": "home_service"},
    }


def test_post_site_profile_with_type_key_records_starter_page_paths(
    admin_client: TestClient,
) -> None:
    res = admin_client.post(URL, json=_with_type_key("en"))

    metadata = assert_api_success(res, resource=RESOURCE, action="update")["data"]["metadata"]
    assert metadata == {
        "site_profile_type_key": "home_service",
        "starter_page_paths": ["/", "/services", "/about", "/service-area", "/contact"],
    }


def test_post_site_profile_starter_page_paths_follow_admin_locale(
    admin_client: TestClient,
) -> None:
    res = admin_client.post(URL, json=_with_type_key("de"))

    metadata = assert_api_success(res, resource=RESOURCE, action="update")["data"]["metadata"]
    assert metadata["starter_page_paths"] == [
        "/",
        "/leistungen",
        "/ueber-uns",
        "/einzugsgebiet",
        "/kontakt",
    ]


def test_post_site_profile_rejects_unknown_status(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json={**SITE_PROFILE_UPDATE, "status": "banana"})

    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )
    assert {detail["loc"][-1] for detail in body["error"]["details"]} == {"status"}


def test_post_site_profile_rejects_is_active(admin_client: TestClient) -> None:
    # The site profile has one state field, status; is_active was removed.
    res = admin_client.post(URL, json={**SITE_PROFILE_UPDATE, "is_active": True})

    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )
    assert {detail["loc"][-1] for detail in body["error"]["details"]} == {"is_active"}


def test_post_site_profile_rejects_setup_question_without_key(admin_client: TestClient) -> None:
    payload = {**SITE_PROFILE_UPDATE, "setup_questions": [{"question": "Missing key?"}]}

    res = admin_client.post(URL, json=payload)

    assert res.status_code == 422, res.text


def test_post_site_profile_rejects_read_only_fields(admin_client: TestClient) -> None:
    # Sending the GET response back unchanged includes id and timestamps.
    current = _get_site_profile(admin_client)

    res = admin_client.post(URL, json=current)

    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )
    rejected = {detail["loc"][-1] for detail in body["error"]["details"]}
    assert rejected == {"id", "created_at", "updated_at"}


def test_post_site_profile_without_read_only_fields_succeeds(admin_client: TestClient) -> None:
    current = _get_site_profile(admin_client)
    editable = {k: v for k, v in current.items() if k not in {"id", "created_at", "updated_at"}}

    res = admin_client.post(URL, json=editable)

    assert_api_success(res, resource=RESOURCE, action="update")
