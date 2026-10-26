from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
from httpx import Response

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.site_profile import assert_site_profile_contract
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.site_profile import (
    SITE_PROFILE_REPLACE,
    SITE_PROFILE_REPLACE_RESULT,
)

URL = "/api/admin/v1/site-profile"
RESOURCE = "admin.site_profile"


def _get_site_profile(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


def _with_localization(**localization: Any) -> dict[str, Any]:
    return {
        **SITE_PROFILE_REPLACE,
        "localization": {**SITE_PROFILE_REPLACE["localization"], **localization},
    }


def _rejected_fields(res: Response) -> set[str]:
    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )
    return {str(detail["loc"][-1]) for detail in body["error"]["details"]}


def _assert_locale_unknown(res: Response) -> None:
    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="ADMIN_I18N_LOCALE_UNKNOWN",
        status_code=422,
    )


def test_get_site_profile_requires_admin(client: TestClient) -> None:
    res = client.get(URL)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_put_site_profile_requires_admin(client: TestClient) -> None:
    res = client.put(URL, json=SITE_PROFILE_REPLACE)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_post_site_profile_is_not_allowed(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json=SITE_PROFILE_REPLACE)

    assert res.status_code == 405, res.text


def test_get_site_profile_returns_defaults_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    site_profile = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_site_profile_contract(site_profile)
    assert site_profile["profile_key"] == "general_website"
    assert site_profile["status"] == "active"
    assert site_profile["localization"]["admin_locale"] == "en"


def test_put_site_profile_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=SITE_PROFILE_REPLACE)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_site_profile_contract(site_profile)
    for key, expected in SITE_PROFILE_REPLACE_RESULT.items():
        assert site_profile[key] == expected, key


def test_put_site_profile_persists(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_PROFILE_REPLACE)

    site_profile = _get_site_profile(admin_client)

    for key, expected in SITE_PROFILE_REPLACE_RESULT.items():
        assert site_profile[key] == expected, key


def test_put_site_profile_resets_omitted_fields_to_defaults(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_PROFILE_REPLACE)
    payload = {key: value for key, value in SITE_PROFILE_REPLACE.items() if key != "agent_notes"}

    res = admin_client.put(URL, json=payload)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert site_profile["agent_notes"] == ""


def test_put_site_profile_requires_localization(admin_client: TestClient) -> None:
    payload = {key: value for key, value in SITE_PROFILE_REPLACE.items() if key != "localization"}

    res = admin_client.put(URL, json=payload)

    assert _rejected_fields(res) == {"localization"}


def test_put_site_profile_requires_every_localization_field(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json={**SITE_PROFILE_REPLACE, "localization": {"admin_locale": "en"}})

    assert _rejected_fields(res) == {"fallback_locale", "enabled_locales"}


def test_put_site_profile_rejects_unknown_status(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json={**SITE_PROFILE_REPLACE, "status": "banana"})

    assert _rejected_fields(res) == {"status"}


def test_put_site_profile_rejects_is_active(admin_client: TestClient) -> None:
    # The site profile has one state field, status; is_active was removed.
    res = admin_client.put(URL, json={**SITE_PROFILE_REPLACE, "is_active": True})

    assert _rejected_fields(res) == {"is_active"}


def test_put_site_profile_rejects_admin_locale_not_enabled(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=_with_localization(admin_locale="de", enabled_locales=["en"]))

    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )
    assert "admin_locale must be one of enabled_locales" in body["error"]["message"]


def test_put_site_profile_rejects_empty_enabled_locales(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=_with_localization(enabled_locales=[]))

    assert _rejected_fields(res) == {"enabled_locales"}


def test_put_site_profile_rejects_enabled_locale_without_translations(
    admin_client: TestClient,
) -> None:
    res = admin_client.put(URL, json=_with_localization(enabled_locales=["en", "de", "fr"]))

    _assert_locale_unknown(res)


def test_put_site_profile_rejects_fallback_locale_without_translations(
    admin_client: TestClient,
) -> None:
    res = admin_client.put(URL, json=_with_localization(fallback_locale="fr"))

    _assert_locale_unknown(res)


def test_put_site_profile_rejected_locale_changes_nothing(admin_client: TestClient) -> None:
    admin_client.put(URL, json=_with_localization(fallback_locale="fr"))

    assert _get_site_profile(admin_client)["profile_key"] == "general_website"


def test_put_site_profile_normalizes_locales(admin_client: TestClient) -> None:
    payload = _with_localization(
        admin_locale=" DE ", fallback_locale="EN", enabled_locales=["en", "DE", "de"]
    )

    res = admin_client.put(URL, json=payload)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert site_profile["localization"] == {
        "admin_locale": "de",
        "fallback_locale": "en",
        "enabled_locales": ["en", "de"],
    }


def test_put_site_profile_maps_media_role_aliases_and_drops_unknown_roles(
    admin_client: TestClient,
) -> None:
    payload = {
        **SITE_PROFILE_REPLACE,
        "media_vocabulary": {"roles": ["hero", "not_a_role", "media_image", "gallery_image"], "collections": []},
    }

    res = admin_client.put(URL, json=payload)

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert site_profile["media_vocabulary"]["roles"] == ["home_image", "media_image"]


def _with_type_key(admin_locale: str) -> dict[str, Any]:
    return {
        **_with_localization(admin_locale=admin_locale),
        "metadata": {"site_profile_type_key": "home_service"},
    }


def test_put_site_profile_with_type_key_records_starter_page_paths(
    admin_client: TestClient,
) -> None:
    res = admin_client.put(URL, json=_with_type_key("en"))

    metadata = assert_api_success(res, resource=RESOURCE, action="update")["data"]["metadata"]
    assert metadata == {
        "site_profile_type_key": "home_service",
        "starter_page_paths": ["/", "/services", "/about", "/service-area", "/contact"],
    }


def test_put_site_profile_starter_page_paths_follow_admin_locale(
    admin_client: TestClient,
) -> None:
    res = admin_client.put(URL, json=_with_type_key("de"))

    metadata = assert_api_success(res, resource=RESOURCE, action="update")["data"]["metadata"]
    assert metadata["starter_page_paths"] == [
        "/",
        "/leistungen",
        "/ueber-uns",
        "/einzugsgebiet",
        "/kontakt",
    ]


def test_put_site_profile_rejects_setup_question_without_key(admin_client: TestClient) -> None:
    payload = {**SITE_PROFILE_REPLACE, "setup_questions": [{"question": "Missing key?"}]}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_site_profile_rejects_read_only_fields(admin_client: TestClient) -> None:
    # Sending the GET response back unchanged includes id and timestamps.
    current = _get_site_profile(admin_client)

    res = admin_client.put(URL, json=current)

    assert _rejected_fields(res) == {"id", "created_at", "updated_at"}


def test_put_site_profile_without_read_only_fields_succeeds(admin_client: TestClient) -> None:
    current = _get_site_profile(admin_client)
    editable = {k: v for k, v in current.items() if k not in {"id", "created_at", "updated_at"}}

    res = admin_client.put(URL, json=editable)

    assert_api_success(res, resource=RESOURCE, action="update")


def test_site_profile_changes_stay_on_their_own_site(sites: TwoSiteOwners) -> None:
    before = _get_site_profile(sites.customer.client)
    customer_pages = sites.customer.client.get("/api/admin/v1/pages").json()["data"]["items"]

    res = sites.landing.client.put(URL, json=SITE_PROFILE_REPLACE)

    assert_api_success(res, resource=RESOURCE, action="update")
    assert _get_site_profile(sites.customer.client) == before
    assert sites.customer.client.get("/api/admin/v1/pages").json()["data"]["items"] == customer_pages
    assert _get_site_profile(sites.landing.client)["label"] == SITE_PROFILE_REPLACE["label"]
