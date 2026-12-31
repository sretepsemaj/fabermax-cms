"""DES-TTL-1: existing JSON storage, strict new booleans and legacy reads."""
from copy import deepcopy

import pytest

from app.services.cms_pages.queries import get_public_page_by_path_db
from tests.support.payloads.cms_pages import (
    create_page,
    page_payload,
    seed_page_row,
    sent_parts,
)


@pytest.mark.parametrize("template", ["content", "contact", "media"])
def test_title_default_and_false_round_trip(admin_client, db, template):
    payload = page_payload("/title", template=template)
    payload["content"].pop("show_page_header", None)
    page = create_page(admin_client, payload)
    assert page["content"]["show_page_header"] is True
    url = f"/api/admin/v1/pages/{page['id']}"
    changed = deepcopy(page["content"])
    changed["show_page_header"] = False
    response = admin_client.patch(url, json={"content": changed})
    assert response.status_code == 200, response.text
    saved = response.json()["data"]["page"]
    assert saved["content"] == changed
    for key in ("title", "nav_label", "seo_title", "seo_description", "path", "show_in_nav"):
        assert saved[key] == page[key]
    assert admin_client.get(url).json()["data"]["page"]["content"] == changed
    public = get_public_page_by_path_db(db, "/title")
    assert public is not None and public["content"] == changed
    response = admin_client.patch(url, json={"seo_description": "Unrelated edit"})
    assert response.status_code == 200, response.text
    assert response.json()["data"]["page"]["content"] == changed
    payload["path"] = "/created-false"
    payload["content"]["show_page_header"] = False
    assert create_page(admin_client, payload)["content"]["show_page_header"] is False
    assert admin_client.patch(url, json={"title": ""}).status_code in (400, 422)


@pytest.mark.parametrize("template", ["content", "contact"])
@pytest.mark.parametrize("bad", ["false", "true", 0, 1, None, [], {}])
def test_title_rejects_non_boolean_on_create_and_update(admin_client, template, bad):
    payload = page_payload("/invalid", template=template)
    payload["content"]["show_page_header"] = bad
    assert admin_client.post("/api/admin/v1/pages", json=payload).status_code in (400, 422)
    page = create_page(admin_client, page_payload("/valid", template=template))
    response = admin_client.patch(f"/api/admin/v1/pages/{page['id']}", json={"content": payload["content"]})
    assert response.status_code in (400, 422), response.text
    # Invalid content must preserve every field, including private review state.
    assert admin_client.get(f"/api/admin/v1/pages/{page['id']}").json()["data"]["page"] == {
        **page, "seo_unchecked": False,
    }


@pytest.mark.parametrize("template", ["content", "contact"])
def test_pre_change_row_defaults_on_read_and_save_without_mutation(admin_client, db, template):
    content = page_payload("/legacy", template=template)["content"]
    assert "show_page_header" not in content
    row = seed_page_row(db, "/legacy", title="Legacy", template=template, content_json=content)
    url = f"/api/admin/v1/pages/{row.id}"
    expected = {**content, "show_page_header": True}
    # Reads add the current built-in layout; the sent values are unchanged.
    assert sent_parts(admin_client.get(url).json()["data"]["page"]["content"]) == sent_parts(expected)
    public = get_public_page_by_path_db(db, "/legacy")
    assert public is not None and sent_parts(public["content"]) == sent_parts(expected)
    db.refresh(row)
    assert row.content_json == content  # GET is not a migration.
    response = admin_client.patch(url, json={"content": content})
    assert response.status_code == 200, response.text
    assert response.json()["data"]["page"]["content"]["show_page_header"] is True
    db.refresh(row)
    assert row.content_json is not None and row.content_json["show_page_header"] is True


@pytest.mark.parametrize("template", ["content", "contact"])
def test_legacy_reads_do_not_validate_away_unrelated_content(admin_client, db, template):
    legacy = {"schema": "old-schema", "sections": [{"unknown": "preserve me"}], "old_key": [1, 2]}
    row = seed_page_row(db, "/legacy-unknown", title="Legacy", template=template, content_json=legacy)
    expected = {**legacy, "show_page_header": True}
    assert admin_client.get(f"/api/admin/v1/pages/{row.id}").json()["data"]["page"]["content"] == expected
    public = get_public_page_by_path_db(db, "/legacy-unknown")
    assert public is not None and public["content"] == expected
    db.refresh(row)
    assert row.content_json == legacy
