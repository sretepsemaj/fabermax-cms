"""DES-ORD-1: shared mapper examples and real temporary-database write boundaries."""
import json
from copy import deepcopy
from pathlib import Path

import pytest

from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages._picture_sections import count_picture_sections
from app.services.cms_pages._templates import prepare_create_fields
from app.services.cms_pages.commands import build_page_row_db, update_admin_page_db
from app.services.cms_pages.errors import CmsPageError
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from tests.support.payloads.cms_pages import (
    create_page,
    page_payload,
    sections_content,
    seed_page_row,
)


def set_design(db, design):
    config = ensure_site_config_row(db)
    config.identity_json = {**config.identity_json, "page_design": design}
    db.commit()


def pictures(n):
    return sections_content(*[
        {"id": f"picture-{i}", "type": "slot_section", "layout": "slot_section.feature_split",
         "content": {"values": {"title": "Picture", "story": "Saved words",
                                "photo": {"source": "path", "path": "/media/photo.webp", "alt": "Photo"}}}}
        for i in range(n)
    ])


def payload(n, template="content", path="/pictures"):
    return {**page_payload(path, template=template), "content": pictures(n)}


def assert_refused(response, n):
    assert response.status_code == 422, response.text
    assert response.json()["error"]["message"] == f"A page can have at most four picture sections; this page has {n}."


def examples():
    source = Path(__file__).resolve().parents[4] / "frontend/tests/site/fixtures/picture-section-counts.json"
    return json.loads(source.read_text().replace("PHOTO", "/media/photo.webp"))


def test_shared_picture_section_counts():
    for case in examples():
        content = sections_content(*case["sections"])
        before = deepcopy(content)
        assert count_picture_sections(content) == case["count"], case["name"]
        assert content == before
    assert "frontend/src/site/read/sections.ts" in (count_picture_sections.__doc__ or "")


def test_an_older_section_type_counts_no_pictures():
    # DES-ONE-5: older types are never drawn, so even a pictured one is not a story picture.
    photo = {"source": "path", "path": "/media/photo.webp", "alt": "Photo"}
    for kind, layout in [("image_link_text", "image_link_text.image_left"), ("content_hero", "content_hero.image_right")]:
        assert count_picture_sections(sections_content({"id": "old", "type": kind, "layout": layout, "content": {"heading": "Old", "body": "Words", "image": photo}})) == 0


@pytest.mark.parametrize("template", ["content", "contact"])
def test_create_update_four_five_and_atomic_refusal(operator_client, db, template):
    set_design(db, "picture_first")
    page = create_page(operator_client, payload(4, template))
    url = f"/api/admin/v1/pages/{page['id']}"
    assert count_picture_sections(page["content"]) == 4
    assert_refused(operator_client.post("/api/admin/v1/pages", json=payload(5, template, "/five")), 5)
    assert_refused(operator_client.patch(url, json={"content": pictures(5), "title": "Must not change", "published": False}), 5)
    stored = operator_client.get(url).json()["data"]["page"]
    for key in ["content", "title", "template", "published"]:
        assert stored[key] == page[key]
    changed = deepcopy(page["content"])
    changed["sections"][0]["content"]["values"]["story"] = "Edited at four"
    response = operator_client.patch(url, json={"content": changed})
    assert response.status_code == 200, response.text
    assert response.json()["data"]["page"]["content"] == changed
    with pytest.raises(CmsPageError, match="at most four"):
        build_page_row_db(db, CmsPageCreate(**payload(5, template, "/direct")))


def test_mixed_parts_and_excluded_contact_photo_save_through_api(operator_client, db):
    set_design(db, "picture_first")
    cases = {case["name"]: case for case in examples()}
    sections = [s for name in ("mixed-four-repeated-image", "plain-and-contact-photo") for s in cases[name]["sections"]]
    data = payload(0)
    data["content"] = sections_content(*sections)
    page = create_page(operator_client, data)
    assert count_picture_sections(page["content"]) == 4
    split = next(s for s in sections if s["layout"] == "slot_section.feature_split")
    proposed = deepcopy(page["content"])
    proposed["sections"].extend({**deepcopy(split), "id": f"extra_{n}"} for n in range(2))
    assert_refused(operator_client.patch(f"/api/admin/v1/pages/{page['id']}", json={"content": proposed}), 6)


@pytest.mark.parametrize("template", ["content", "contact"])
def test_existing_five_remains_editable_but_cannot_increase(operator_client, db, template):
    set_design(db, "classic")
    legacy = prepare_create_fields(CmsPageCreate(**payload(5, template)))
    row = seed_page_row(db, '/pictures', template=template, content_json=legacy['content'])
    page = operator_client.get(f'/api/admin/v1/pages/{row.id}').json()['data']['page']
    url = f"/api/admin/v1/pages/{page['id']}"
    set_design(db, "picture_first")
    response = operator_client.patch(url, json={"title": "Metadata edit"})
    assert response.status_code == 200
    assert count_picture_sections(response.json()["data"]["page"]["content"]) == 5
    changed = deepcopy(page["content"])
    changed["sections"][0]["content"]["values"]["story"] = "Edited without adding"
    response = operator_client.patch(url, json={"content": changed})
    assert response.status_code == 200, response.text
    assert response.json()["data"]["page"]["content"] == changed
    assert_refused(operator_client.patch(url, json={"content": pictures(6)}), 6)
    assert operator_client.get(url).json()["data"]["page"]["content"] == changed
    changed["sections"].pop()
    assert operator_client.patch(url, json={"content": changed}).status_code == 200
    assert_refused(operator_client.patch(url, json={"content": pictures(5)}), 5)


@pytest.mark.parametrize("design", ["classic", None])
@pytest.mark.parametrize("template", ["content", "contact"])
def test_classic_and_missing_design_unchanged(operator_client, db, design, template):
    set_design(db, design)
    assert_refused(operator_client.post('/api/admin/v1/pages', json=payload(5, template)), 5)
    page = create_page(operator_client, payload(4, template))
    assert_refused(operator_client.patch(f"/api/admin/v1/pages/{page['id']}", json={"content": pictures(6)}), 6)


def test_other_templates_and_effective_update_template(operator_client, db):
    # Legacy Home predates DES-ALL-3's new-write capability restriction.
    set_design(db, "classic")
    home = seed_page_row(db, '/', template='home', content_json=pictures(5))
    media = create_page(operator_client, {**page_payload('/gallery', template='media'), 'content': {}})
    set_design(db, "picture_first")
    assert count_picture_sections(home.content_json) == 5
    assert media["template"] == "media"
    url = f"/api/admin/v1/pages/{media['id']}"
    assert_refused(operator_client.patch(url, json={"template": "content", "content": pictures(5)}), 5)
    assert operator_client.get(url).json()["data"]["page"]["template"] == "media"
    # A template-only edit uses the stored content and its repair allowance.
    page = seed_page_row(db, "/old", template="content", content_json=pictures(5))
    saved = update_admin_page_db(db, page, CmsPageUpdate(template="contact"))
    assert saved["template"] == "contact" and count_picture_sections(saved["content"]) == 5


def test_tenant_settings_and_foreign_row_cannot_bypass_limit(db, sites):
    with use_site(sites.customer.site.id):
        set_design(db, "picture_first")
        row = seed_page_row(db, "/customer", template="content", content_json=pictures(4))
        before = deepcopy(row.content_json)
    with use_site(sites.landing.site.id):
        set_design(db, "classic")
        with pytest.raises(CmsPageError, match='at most four'):
            build_page_row_db(db, CmsPageCreate(**payload(5)))
        with pytest.raises(CmsPageError):
            update_admin_page_db(db, row, CmsPageUpdate(content=pictures(5), published=False))
        assert row.content_json == before and row.published
    with use_site(sites.customer.site.id), pytest.raises(CmsPageError, match="at most four"):
        build_page_row_db(db, CmsPageCreate(**payload(5)))
