from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.i18n import assert_i18n_messages_contract
from tests.support.contracts.site_profile import assert_site_profile_contract
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.site_profile import SITE_PROFILE_REPLACE

URL = "/api/admin/v1/i18n"
LANGUAGE_URL = "/api/admin/v1/i18n/language"
RESOURCE = "admin.i18n"
NAMESPACE = "admin/header_nav/actions"
SAVE_KEY = "admin.header_nav.actions.save"


def _get_messages(client: TestClient, **params: str) -> dict[str, Any]:
    res = client.get(URL, params={"namespaces": NAMESPACE, **params})
    data = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_i18n_messages_contract(data)
    return data


def _enable_only_english(client: TestClient) -> None:
    payload = {
        **SITE_PROFILE_REPLACE,
        "localization": {"admin_locale": "en", "fallback_locale": "en", "enabled_locales": ["en"]},
    }
    assert_api_success(
        client.put("/api/admin/v1/site-profile", json=payload),
        resource="admin.site_profile",
        action="update",
    )


def _admin_locale(client: TestClient) -> str:
    res = client.get("/api/admin/v1/site-profile")
    data = assert_api_success(res, resource="admin.site_profile", action="get")["data"]
    return data["localization"]["admin_locale"]


def test_get_i18n_works_without_login(client: TestClient) -> None:
    data = _get_messages(client)

    assert data["locale"] == "en"
    assert data["fallback_locale"] == "en"
    assert data["messages"][SAVE_KEY] == "Save header settings"


def test_get_i18n_returns_only_requested_namespaces(client: TestClient) -> None:
    data = _get_messages(client)

    assert data["namespaces"] == [NAMESPACE]
    assert data["messages"]
    assert all(key.startswith("admin.header_nav.actions.") for key in data["messages"])


def test_get_i18n_merges_several_namespaces(client: TestClient) -> None:
    res = client.get(URL, params={"namespaces": f"{NAMESPACE},admin/footer/actions"})

    data = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert data["namespaces"] == [NAMESPACE, "admin/footer/actions"]
    assert any(key.startswith("admin.header_nav.actions.") for key in data["messages"])
    assert any(key.startswith("admin.footer.actions.") for key in data["messages"])


def test_get_i18n_ignores_duplicate_namespaces(client: TestClient) -> None:
    res = client.get(URL, params={"namespaces": f"{NAMESPACE}, {NAMESPACE}"})

    data = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert data["namespaces"] == [NAMESPACE]


def test_get_i18n_returns_requested_enabled_locale(client: TestClient) -> None:
    data = _get_messages(client, locale="de")

    assert data["locale"] == "de"
    assert data["messages"][SAVE_KEY] == "SPEICHERN"


def test_get_i18n_falls_back_for_locale_not_enabled(client: TestClient) -> None:
    data = _get_messages(client, locale="fr")

    assert data["locale"] == "en"
    assert data["messages"][SAVE_KEY] == "Save header settings"


def test_get_i18n_requires_namespaces(client: TestClient) -> None:
    res = client.get(URL)

    assert res.status_code == 422, res.text


def test_post_language_requires_admin(client: TestClient) -> None:
    res = client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_post_language_changes_admin_locale(admin_client: TestClient) -> None:
    res = admin_client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    site_profile = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_site_profile_contract(site_profile)
    assert site_profile["localization"]["admin_locale"] == "de"
    assert _admin_locale(admin_client) == "de"


def test_post_language_normalizes_locale_case(admin_client: TestClient) -> None:
    admin_client.post(LANGUAGE_URL, json={"admin_locale": " DE "})

    assert _admin_locale(admin_client) == "de"


def test_get_i18n_uses_admin_locale_after_language_change(admin_client: TestClient) -> None:
    admin_client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    data = _get_messages(admin_client)

    assert data["locale"] == "de"
    assert data["messages"][SAVE_KEY] == "SPEICHERN"


def test_post_language_rejects_locale_not_enabled(admin_client: TestClient) -> None:
    res = admin_client.post(LANGUAGE_URL, json={"admin_locale": "fr"})

    assert res.status_code == 422, res.text


def test_post_language_rejects_locale_without_translations(admin_client: TestClient) -> None:
    res = admin_client.post(LANGUAGE_URL, json={"admin_locale": "fr"})

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="ADMIN_I18N_LOCALE_UNKNOWN",
        status_code=422,
    )


def test_post_language_rejects_translated_locale_that_is_disabled(admin_client: TestClient) -> None:
    _enable_only_english(admin_client)

    res = admin_client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="ADMIN_I18N_LOCALE_NOT_ENABLED",
        status_code=422,
    )


def test_post_language_rejected_locale_keeps_admin_locale(admin_client: TestClient) -> None:
    admin_client.post(LANGUAGE_URL, json={"admin_locale": "fr"})

    assert _admin_locale(admin_client) == "en"


def test_post_language_rejects_missing_locale(admin_client: TestClient) -> None:
    res = admin_client.post(LANGUAGE_URL, json={})

    assert res.status_code == 422, res.text


def test_post_language_rejects_blank_locale(admin_client: TestClient) -> None:
    res = admin_client.post(LANGUAGE_URL, json={"admin_locale": "  "})

    assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )


def test_language_change_stays_on_its_own_site(sites: TwoSiteOwners) -> None:
    res = sites.customer.client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    assert_api_success(res, resource=RESOURCE, action="update")
    assert _admin_locale(sites.customer.client) == "de"
    assert _admin_locale(sites.landing.client) == "en"


def test_admin_messages_use_the_language_of_the_members_site(sites: TwoSiteOwners) -> None:
    sites.customer.client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    assert _get_messages(sites.customer.client)["locale"] == "de"
    assert _get_messages(sites.landing.client)["locale"] == "en"


def test_admin_messages_before_login_use_the_default_sites_language(
    client: TestClient, sites: TwoSiteOwners
) -> None:
    # The login page on a customer's address does not reveal that site's settings.
    sites.customer.client.post(LANGUAGE_URL, json={"admin_locale": "de"})

    res = client.get(URL, params={"namespaces": NAMESPACE}, headers=on_site(sites.customer.site))

    assert assert_api_success(res, resource=RESOURCE, action="get")["data"]["locale"] == "en"
