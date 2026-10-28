from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error
from tests.support.helpers.menu import RESOURCE, URL, lines, menu_after, shop_site
from tests.support.payloads.cms_pages import create_page, page_payload

PAGES = "/api/admin/v1/pages"


def _group(client: TestClient, page_ids: list[int], label: str = "Jewelry") -> dict:
    return menu_after(client, "group", {"page_ids": page_ids, "label": label}, action="create")


def test_group_puts_pages_under_a_new_item_where_the_first_one_was(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = _group(admin_client, [ids["earrings"], ids["necklaces"]])

    assert lines(menu) == ["Jewelry", "  Earrings", "  Necklaces", "About", "Contact"]


def test_grouping_galleries_makes_a_gallery_page_at_the_labels_address(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    group = _group(admin_client, [ids["earrings"], ids["necklaces"]])["items"][0]

    page = admin_client.get(f"{PAGES}/{group['page_id']}").json()["data"]["page"]
    assert (page["path"], page["template"], page["published"]) == ("/jewelry", "media", True)
    assert page["content"]["page_header"]["heading"] == "Jewelry"


def test_grouping_other_pages_makes_a_plain_page(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    group = _group(admin_client, [ids["about"], ids["contact"]], label="Studio")["items"][-1]

    assert admin_client.get(f"{PAGES}/{group['page_id']}").json()["data"]["page"]["template"] == "content"


def test_a_top_level_page_at_the_labels_address_becomes_the_group(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    jewelry = create_page(admin_client, {**page_payload("/jewelry", title="Jewelry", template="media"), "show_in_nav": False})

    menu = _group(admin_client, [ids["earrings"], ids["necklaces"]])

    assert menu["items"][0]["page_id"] == jewelry["id"]


def test_a_taken_address_that_cannot_be_the_group_gets_a_free_one(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    _group(admin_client, [ids["earrings"], ids["necklaces"]])

    # /earrings is inside the Jewelry group, so it cannot become a group itself.
    group = _group(admin_client, [ids["about"], ids["contact"]], label="Earrings")["items"][-1]

    assert admin_client.get(f"{PAGES}/{group['page_id']}").json()["data"]["page"]["path"] == "/earrings-2"


def test_a_top_level_page_named_like_the_label_becomes_the_group_even_in_the_menu(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = _group(admin_client, [ids["earrings"], ids["necklaces"]], label="About")

    assert lines(menu) == ["About", "  Earrings", "  Necklaces", "Contact"]


def test_group_can_bring_in_a_page_that_was_out_of_the_menu(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    admin_client.patch(f"{PAGES}/{ids['necklaces']}", json={"show_in_nav": False})

    menu = _group(admin_client, [ids["earrings"], ids["necklaces"]])

    assert lines(menu)[:3] == ["Jewelry", "  Earrings", "  Necklaces"]


def test_group_refuses_home(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    res = admin_client.post(f"{URL}/group", json={"page_ids": [ids["home"]], "label": "Jewelry"})

    assert_api_error(res, resource=RESOURCE, action="create", code="ADMIN_MENU_HOME", status_code=422)


def test_a_group_cannot_go_inside_another_group(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    jewelry = _group(admin_client, [ids["earrings"], ids["necklaces"]])["items"][0]

    res = admin_client.post(f"{URL}/group", json={"page_ids": [jewelry["page_id"]], "label": "Shop"})

    assert_api_error(res, resource=RESOURCE, action="create", code="ADMIN_MENU_TOO_DEEP", status_code=422)


def test_group_refuses_an_unknown_page_and_changes_nothing(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    res = admin_client.post(f"{URL}/group", json={"page_ids": [ids["earrings"], 9999], "label": "Jewelry"})

    assert_api_error(res, resource=RESOURCE, action="create", code="ADMIN_MENU_PAGE_UNKNOWN", status_code=404)
    assert admin_client.get(f"{PAGES}").json()["meta"]["count"] == 5


def test_group_rejects_an_empty_label(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    res = admin_client.post(f"{URL}/group", json={"page_ids": [ids["earrings"]], "label": "  "})

    assert_api_error(res, resource=RESOURCE, action="create", code="VALIDATION_ERROR", status_code=422)


def test_grouping_into_an_existing_group_keeps_its_place(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    _group(admin_client, [ids["earrings"], ids["necklaces"]])

    menu = _group(admin_client, [ids["earrings"], ids["necklaces"]])

    assert lines(menu) == ["Jewelry", "  Earrings", "  Necklaces", "About", "Contact"]
