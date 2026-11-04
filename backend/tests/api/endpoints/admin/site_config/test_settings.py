from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import SiteConfig
from app.services.sites.context import use_site
from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.site_config import (
    assert_site_config_contract,
    assert_site_config_matches_update,
)
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.site_config import (
    LOGO_FILE_PATH,
    LOGO_MEDIA_KEY,
    LOGO_THUMB_PATH,
    SITE_CONFIG_UPDATE,
    seed_logo_media,
)

URL = "/api/admin/v1/site-config"
RESOURCE = "admin.site_config"


def _get_site_config(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


def _without_updated_at(site_config: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in site_config.items() if key != "updated_at"}


@pytest.mark.parametrize(
    ("method", "body"),
    [("get", None), ("put", SITE_CONFIG_UPDATE), ("patch", {"seo_defaults": {"title": "X"}})],
)
def test_site_config_route_requires_admin(
    client: TestClient,
    method: str,
    body: dict[str, Any] | None,
) -> None:
    res = client.request(method.upper(), URL, json=body)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_get_site_config_returns_defaults_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    site_config = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_site_config_contract(site_config)
    assert site_config["identity"]["site_name"] == "My Site"
    assert site_config["theme"]["colors"]["header"]["bg"] is not None


def test_put_site_config_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    site_config = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_site_config_contract(site_config)
    assert_site_config_matches_update(site_config, SITE_CONFIG_UPDATE)


def test_put_site_config_persists(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    site_config = _get_site_config(admin_client)

    assert_site_config_matches_update(site_config, SITE_CONFIG_UPDATE)


def test_put_site_config_fills_omitted_theme_values_with_defaults(
    admin_client: TestClient,
) -> None:
    defaults = _get_site_config(admin_client)["theme"]

    res = admin_client.put(URL, json={"identity": {"site_name": "Only A Name"}})

    theme = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]
    assert theme["layout"] == defaults["layout"]
    assert theme["radius"] == defaults["radius"]
    assert theme["colors"]["header"] == defaults["colors"]["header"]


def test_put_site_config_rejects_brand_block(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "brand": {"site_name_font": "Georgia, serif"}}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_site_config_returns_only_nested_colors(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    colors = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["colors"]
    assert set(colors) == {"page", "header", "footer", "button", "palette"}


def test_put_site_config_rejects_theme_primary_font(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "theme": {**SITE_CONFIG_UPDATE["theme"], "primary_font": "Inter"}}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_patch_site_config_clears_brand_font(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    res = admin_client.patch(URL, json={"theme": {"fonts": {"brand": None}}})

    fonts = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["fonts"]
    assert fonts["brand"] is None
    assert _get_site_config(admin_client)["theme"]["fonts"]["brand"] is None


def test_patch_site_config_rejects_flat_theme_color(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    res = admin_client.patch(URL, json={"theme": {"colors": {"bg": "#000000"}}})

    assert res.status_code == 422, res.text
    page = _get_site_config(admin_client)["theme"]["colors"]["page"]
    assert page == SITE_CONFIG_UPDATE["theme"]["colors"]["page"]


def test_patch_site_config_clearing_a_color_restores_the_default(admin_client: TestClient) -> None:
    defaults = _get_site_config(admin_client)["theme"]["colors"]["page"]
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    res = admin_client.patch(URL, json={"theme": {"colors": {"page": {"bg": None}}}})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["colors"]["page"]
    assert page["bg"] == defaults["bg"]


@pytest.mark.parametrize("field", ["logo_path", "logo_thumb_path"])
def test_put_site_config_rejects_logo_paths(admin_client: TestClient, field: str) -> None:
    payload = {**SITE_CONFIG_UPDATE, "identity": {**SITE_CONFIG_UPDATE["identity"], field: "/logo.svg"}}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_patch_site_config_rejects_logo_path(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"identity": {"logo_path": "/logo.svg"}})

    assert res.status_code == 422, res.text


def test_site_config_logo_paths_come_from_logo_media(admin_client: TestClient, db: Session) -> None:
    seed_logo_media(db)

    res = admin_client.patch(URL, json={"identity": {"logo_media_key": LOGO_MEDIA_KEY}})

    identity = assert_api_success(res, resource=RESOURCE, action="update")["data"]["identity"]
    assert identity["logo_path"] == LOGO_FILE_PATH
    assert identity["logo_thumb_path"] == LOGO_THUMB_PATH


def test_site_config_logo_paths_are_empty_when_logo_media_is_deleted(
    admin_client: TestClient,
    db: Session,
) -> None:
    media = seed_logo_media(db)
    admin_client.patch(URL, json={"identity": {"logo_media_key": LOGO_MEDIA_KEY}})
    media.is_deleted = True
    db.commit()

    identity = _get_site_config(admin_client)["identity"]

    assert identity["logo_media_key"] == LOGO_MEDIA_KEY
    assert identity["logo_path"] is None
    assert identity["logo_thumb_path"] is None


def test_patch_site_config_changes_only_given_fields(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)
    before = _get_site_config(admin_client)

    res = admin_client.patch(URL, json={"seo_defaults": {"title": "Patched title"}})

    after = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert after["seo_defaults"] == {**before["seo_defaults"], "title": "Patched title"}
    expected = _without_updated_at(before)
    expected["seo_defaults"] = after["seo_defaults"]
    assert _without_updated_at(after) == expected


def test_patch_site_config_merges_nested_theme_values(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    res = admin_client.patch(URL, json={"theme": {"colors": {"header": {"bg": "#123456"}}}})

    theme = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]
    expected_header = {**SITE_CONFIG_UPDATE["theme"]["colors"]["header"], "bg": "#123456"}
    assert theme["colors"]["header"] == expected_header
    assert theme["colors"]["footer"] == SITE_CONFIG_UPDATE["theme"]["colors"]["footer"]
    assert theme["fonts"] == SITE_CONFIG_UPDATE["theme"]["fonts"]


def test_patch_site_config_persists(admin_client: TestClient) -> None:
    admin_client.patch(URL, json={"identity": {"site_name": "Patched Site"}})

    site_config = _get_site_config(admin_client)

    assert site_config["identity"]["site_name"] == "Patched Site"


def test_put_site_config_rejects_non_string_site_name(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "identity": {"site_name": ["not", "a", "string"]}}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_patch_site_config_rejects_non_object_theme(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": "dark"})

    assert res.status_code == 422, res.text


def test_patch_site_config_rejects_null_site_name(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"identity": {"site_name": None}})

    assert res.status_code == 422, res.text


def test_rejected_null_site_name_leaves_site_readable(admin_client: TestClient) -> None:
    before = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="get")

    admin_client.patch(URL, json={"identity": {"site_name": None}})

    after = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="get")
    assert after["data"]["identity"]["site_name"] == before["data"]["identity"]["site_name"]
    header = admin_client.get("/api/admin/v1/header-nav")
    assert header.status_code == 200, header.text


def test_put_site_config_rejects_unknown_field(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "typo_field": 1}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_site_config_validation_error_uses_envelope(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "identity": {"site_name": ["not", "a", "string"]}}

    res = admin_client.put(URL, json=payload)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="VALIDATION_ERROR",
        status_code=422,
    )


def test_site_config_changes_stay_on_their_own_site(sites: TwoSiteOwners) -> None:
    before = _without_updated_at(_get_site_config(sites.customer.client))

    put = sites.landing.client.put(URL, json=SITE_CONFIG_UPDATE)
    patch = sites.landing.client.patch(URL, json={"seo_defaults": {"title": "Patched"}})

    assert_api_success(put, resource=RESOURCE, action="update")
    assert_api_success(patch, resource=RESOURCE, action="update")
    assert _without_updated_at(_get_site_config(sites.customer.client)) == before
    landing = _get_site_config(sites.landing.client)
    assert landing["identity"]["site_name"] == SITE_CONFIG_UPDATE["identity"]["site_name"]
    assert landing["seo_defaults"]["title"] == "Patched"


def test_logo_key_of_another_sites_media_does_not_resolve(sites: TwoSiteOwners, db: Session) -> None:
    with use_site(sites.landing.site.id):
        seed_logo_media(db)
    identity = {**SITE_CONFIG_UPDATE["identity"], "logo_media_key": LOGO_MEDIA_KEY}

    res = sites.customer.client.put(URL, json={**SITE_CONFIG_UPDATE, "identity": identity})

    saved = assert_api_success(res, resource=RESOURCE, action="update")["data"]["identity"]
    assert (saved["logo_path"], saved["logo_thumb_path"]) == (None, None)


def test_a_fresh_site_has_the_standard_scale(admin_client: TestClient) -> None:
    theme = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="get")["data"]["theme"]

    assert theme["scale"] == {"text_size": "standard", "contrast": "balanced", "spacing": "comfortable", "motion": "subtle", "pictures": "whole"}


def test_patch_site_config_sets_one_scale_choice(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": {"scale": {"contrast": "dramatic"}}})

    scale = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["scale"]
    assert scale == {"text_size": "standard", "contrast": "dramatic", "spacing": "comfortable", "motion": "subtle", "pictures": "whole"}


def test_patch_site_config_rejects_an_unknown_scale_choice(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": {"scale": {"spacing": "huge"}}})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_a_stored_scale_value_that_is_not_a_choice_reads_as_the_default(admin_client: TestClient, db: Session) -> None:
    admin_client.get(URL)
    row = db.query(SiteConfig).one()
    row.theme_json = {**row.theme_json, "scale": {"text_size": "gigantic", "contrast": "dramatic"}}
    db.commit()

    scale = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="get")["data"]["theme"]["scale"]
    assert scale == {"text_size": "standard", "contrast": "dramatic", "spacing": "comfortable", "motion": "subtle", "pictures": "whole"}


def test_patch_site_config_sets_the_motion(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": {"scale": {"motion": "lively"}}})

    scale = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["scale"]
    assert scale["motion"] == "lively"


def test_patch_site_config_rejects_an_unknown_motion(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": {"scale": {"motion": "wild"}}})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_patch_site_config_sets_pictures_filled(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": {"scale": {"pictures": "filled"}}})

    scale = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["scale"]
    assert scale["pictures"] == "filled"


def test_patch_site_config_rejects_an_unknown_pictures_choice(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": {"scale": {"pictures": "stretched"}}})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)
