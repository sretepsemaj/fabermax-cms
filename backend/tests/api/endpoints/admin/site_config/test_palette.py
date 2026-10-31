from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.site_config import assert_palette_contract
from tests.support.payloads.site_config import SITE_CONFIG_UPDATE

URL = "/api/admin/v1/site-config"
RESOURCE = "admin.site_config"

PALETTE = {
    "background": "#fafaf7",
    "surface": "#f1f0ea",
    "text": "#16181d",
    "soft_text": "#5b6170",
    "brand": "#be123c",
    "accent": "#0f766e",
    "dark": "#16181d",
}


def _palette(res: Any, action: str = "get") -> dict[str, Any]:
    return assert_api_success(res, resource=RESOURCE, action=action)["data"]["theme"]["colors"]["palette"]


def _patch_palette(client: TestClient, palette: dict[str, Any]) -> Any:
    return client.patch(URL, json={"theme": {"colors": {"palette": palette}}})


def test_a_fresh_site_reads_its_palette_from_its_colors(admin_client: TestClient) -> None:
    palette = _palette(admin_client.get(URL))

    assert palette["source"] == "site_colors"
    assert palette["worked_out"] is not None


def test_patch_site_config_stores_a_palette(admin_client: TestClient) -> None:
    _patch_palette(admin_client, PALETTE)

    palette = _palette(admin_client.get(URL))

    assert {key: palette[key] for key in PALETTE} == PALETTE
    assert palette["source"] == "human"


def test_patch_site_config_changes_one_palette_color(admin_client: TestClient) -> None:
    _patch_palette(admin_client, PALETTE)

    palette = _palette(_patch_palette(admin_client, {"brand": "#1d4ed8"}), "update")

    assert (palette["brand"], palette["accent"]) == ("#1d4ed8", PALETTE["accent"])


def test_patch_site_config_rejects_an_unreadable_palette(admin_client: TestClient) -> None:
    res = _patch_palette(admin_client, {**PALETTE, "soft_text": "#d4d4d4"})

    assert_api_error(res, resource=RESOURCE, action="update", code="PALETTE_UNREADABLE", status_code=422)


def test_patch_site_config_rejects_a_palette_missing_a_color(admin_client: TestClient) -> None:
    res = _patch_palette(admin_client, {"brand": "#1d4ed8"})

    assert_api_error(res, resource=RESOURCE, action="update", code="PALETTE_UNREADABLE", status_code=422)


def test_a_refused_palette_is_not_stored(admin_client: TestClient) -> None:
    _patch_palette(admin_client, {**PALETTE, "text": "#eeeeee"})

    assert _palette(admin_client.get(URL))["source"] == "site_colors"


def test_patch_site_config_rejects_an_unknown_palette_source(admin_client: TestClient) -> None:
    res = _patch_palette(admin_client, {**PALETTE, "source": "guess"})

    assert res.status_code == 422


def test_sending_source_site_colors_clears_a_stored_palette(admin_client: TestClient) -> None:
    _patch_palette(admin_client, PALETTE)

    palette = _palette(_patch_palette(admin_client, {"source": "site_colors"}), "update")

    # Read from the site's colors again: those the palette set, with Accent back to Brand.
    assert palette["source"] == "site_colors"
    assert (palette["brand"], palette["accent"]) == (PALETTE["brand"], PALETTE["brand"])


def test_put_site_config_rejects_an_unreadable_palette(admin_client: TestClient) -> None:
    body = {**SITE_CONFIG_UPDATE, "theme": {**SITE_CONFIG_UPDATE["theme"], "colors": {
        **SITE_CONFIG_UPDATE["theme"]["colors"], "palette": {**PALETTE, "text": "#eeeeee"},
    }}}

    res = admin_client.put(URL, json=body)

    assert_api_error(res, resource=RESOURCE, action="update", code="PALETTE_UNREADABLE", status_code=422)


def test_a_stored_palette_sets_the_page_and_button_colors(admin_client: TestClient) -> None:
    res = _patch_palette(admin_client, PALETTE)

    colors = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["colors"]
    assert (colors["page"]["bg"], colors["page"]["text"]) == (PALETTE["background"], PALETTE["text"])
    assert colors["button"]["bg"] == PALETTE["brand"]


def test_with_a_stored_palette_page_colors_sent_are_replaced(admin_client: TestClient) -> None:
    _patch_palette(admin_client, PALETTE)

    res = admin_client.patch(URL, json={"theme": {"colors": {"page": {"bg": "#000000"}}}})

    colors = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["colors"]
    assert colors["page"]["bg"] == PALETTE["background"]


def test_put_site_config_stores_a_ready_palette(admin_client: TestClient) -> None:
    ready = assert_api_success(admin_client.get(f"{URL}/palettes"), resource=RESOURCE, action="get")["data"][0]
    stored = {key: value for key, value in ready["palette"].items() if key != "worked_out"}
    body = {**SITE_CONFIG_UPDATE, "theme": {**SITE_CONFIG_UPDATE["theme"], "colors": {
        **SITE_CONFIG_UPDATE["theme"]["colors"], "palette": stored,
    }}}

    palette = _palette(admin_client.put(URL, json=body), "update")

    assert (palette["source"], palette["ready_key"]) == ("ready", ready["key"])


def test_ready_palettes_require_admin(client: TestClient) -> None:
    res = client.get(f"{URL}/palettes")

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_ready_palettes_list_each_palette(admin_client: TestClient) -> None:
    ready = assert_api_success(admin_client.get(f"{URL}/palettes"), resource=RESOURCE, action="get")["data"]

    assert len(ready) >= 12
    assert_palette_contract(ready[0]["palette"])
