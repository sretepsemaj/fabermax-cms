from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.payloads.cms_pages import create_page, page_payload

URL = "/api/admin/v1/menu"
RESOURCE = "admin.menu"


def shop_site(client: TestClient) -> dict[str, int]:
    """A small shop: Home, then Earrings, Necklaces (galleries), About and Contact, in that menu order."""
    ids = {"home": create_page(client, {**page_payload("/", title="Home", template="home"), "show_in_nav": False})["id"]}
    for order, (path, title, template) in enumerate(
        [("/earrings", "Earrings", "media"), ("/necklaces", "Necklaces", "media"),
         ("/about", "About", "content"), ("/contact", "Contact", "contact")],
        start=1,
    ):
        ids[path.strip("/")] = create_page(client, page_payload(path, title=title, template=template, nav_order=order))["id"]
    return ids


def lines(menu: dict[str, Any]) -> list[str]:
    """The menu as text: one line per item, pages under a group indented."""
    out = []
    for item in menu["items"]:
        out.append(item["label"])
        out.extend(f"  {child['label']}" for child in item["children"])
    return out


def menu_after(client: TestClient, route: str, body: dict[str, Any], action: str = "update") -> dict[str, Any]:
    res = client.post(f"{URL}/{route}", json=body)
    return assert_api_success(res, resource=RESOURCE, action=action)["data"]["menu"]


def read_menu(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]["menu"]
