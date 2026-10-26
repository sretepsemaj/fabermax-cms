from __future__ import annotations

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import page_payload

APPLY_URL = "/api/orion/v1/pages/contact/apply"
RESOURCE = "admin.orion.pages.contact"


def test_contact_proposal_cannot_be_applied_to_another_sites_page(sites: TwoSiteOwners) -> None:
    created = sites.landing.client.post("/api/admin/v1/pages", json=page_payload("/contact", template="contact"))
    page = assert_api_success(created, resource="admin.pages", action="create", status_code=201)["data"]["page"]
    proposal = {"template": "contact", "content": page["content"]}

    res = sites.customer.client.post(APPLY_URL, json={"page_id": page["id"], "proposal": proposal})

    assert_api_error(res, resource=RESOURCE, action="apply", code="ORION_CONTACT_PAGE_NOT_FOUND", status_code=404)
    own = sites.landing.client.post(APPLY_URL, json={"page_id": page["id"], "proposal": proposal})
    assert_api_success(own, resource=RESOURCE, action="apply")
