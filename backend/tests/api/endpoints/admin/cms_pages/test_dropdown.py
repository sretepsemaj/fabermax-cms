"""DES-MNU-2: the page choice crosses both read boundaries and snapshot export."""
from app.services.export.snapshot import build_export_snapshot_db
from tests.support.helpers.cms_pages import page_url
from tests.support.payloads.cms_pages import create_page, page_payload

FIELD = "show_children_as_dropdown"


def test_saved_dropdown_round_trip(admin_client, client, db):
    parent = create_page(admin_client, page_payload("/parent"))
    assert parent[FIELD] is True
    url = page_url(parent["id"])
    for enabled in (False, True, False):
        assert admin_client.patch(url, json={FIELD: enabled}).is_success
        assert admin_client.patch(url, json={"nav_label": "Parent"}).is_success
        assert admin_client.get(url).json()["data"]["page"][FIELD] is enabled
        public = client.get("/api/public/v1/pages/by-path", params={"path": "/parent"})
        assert public.json()["data"]["page"][FIELD] is enabled
        pages = build_export_snapshot_db(db)["pages"]
        assert next(p for p in pages if p["id"] == parent["id"])[FIELD] is enabled

    for invalid in (None, "false", 0, [], {}):
        assert admin_client.patch(url, json={FIELD: invalid, "title": "Rejected"}).status_code == 422
        saved = admin_client.get(url).json()["data"]["page"]
        assert saved[FIELD] is False and saved["title"] == parent["title"]
        refused = admin_client.post("/api/admin/v1/pages", json={**page_payload("/off"), FIELD: invalid})
        assert refused.status_code == 422
    assert create_page(admin_client, {**page_payload("/off"), FIELD: False})[FIELD] is False
