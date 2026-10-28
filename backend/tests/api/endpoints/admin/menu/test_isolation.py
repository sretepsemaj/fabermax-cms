from __future__ import annotations

from tests.support.helpers.menu import URL
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import create_page, page_payload


def test_menu_shows_only_the_sites_own_pages(sites: TwoSiteOwners) -> None:
    create_page(sites.landing.client, page_payload("/pricing", title="Pricing"))
    create_page(sites.customer.client, page_payload("/earrings", title="Earrings"))

    items = sites.customer.client.get(URL).json()["data"]["menu"]["items"]

    assert [item["label"] for item in items] == ["Earrings"]


def test_another_sites_page_cannot_be_grouped(sites: TwoSiteOwners) -> None:
    other = create_page(sites.landing.client, page_payload("/pricing"))

    res = sites.customer.client.post(f"{URL}/group", json={"page_ids": [other["id"]], "label": "Shop"})

    assert res.status_code == 404


def test_undo_only_takes_back_the_sites_own_change(sites: TwoSiteOwners) -> None:
    page = create_page(sites.landing.client, page_payload("/pricing"))
    sites.landing.client.post(f"{URL}/rename", json={"page_id": page["id"], "label": "Prices"})

    res = sites.customer.client.post(f"{URL}/undo")

    assert res.status_code == 409
