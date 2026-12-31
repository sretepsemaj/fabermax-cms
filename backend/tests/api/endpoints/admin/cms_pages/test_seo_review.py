from __future__ import annotations

import json

import pytest

from app.models import CmsPage
from app.services.cms_pages._serializers import serialize_page_row
from app.services.export.snapshot import build_export_snapshot_db
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from tests.support.helpers.site_import_saved import deny_network
from tests.support.payloads.cms_pages import page_payload, sent_parts

URL = "/api/admin/v1/pages"


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


@pytest.fixture
def marked_page(db, sites):
    response = sites.landing.client.post(URL, json={
        **page_payload("/review"), "published": True,
        "seo_title": "Old words", "seo_description": "Old description",
    })
    assert response.status_code == 201
    row = db.get(CmsPage, response.json()["data"]["page"]["id"])
    assert row is not None and row.seo_unchecked is False
    row.seo_unchecked = True
    db.commit()
    return row


@pytest.mark.parametrize("payload", [
    {"title": "Changed heading", "seo_title": "Old words", "seo_description": "Old description"},
    {"content": page_payload("/review", title="Changed paragraph")["content"],
     "seo_title": "Old words", "seo_description": "Old description"},
    {"content": page_payload("/review", title="Content only")["content"]},
    {"title": "Changed heading"},
    {"nav_label": "Menu name", "nav_order": 3, "show_in_nav": True},
    {"seo_title": "Old words"},
    {"seo_description": "Old description"},
    {"seo_checked": False},
    {"seo_title": "Old words", "seo_description": "Old description", "seo_checked": False},
    {},
])
def test_same_value_full_form_content_only_and_unrelated_saves_keep_review_mark(db, sites, marked_page, payload):
    response = sites.landing.client.patch(f"{URL}/{marked_page.id}", json=payload)
    assert response.status_code == 200, response.text
    db.refresh(marked_page)
    assert marked_page.seo_unchecked is True
    assert marked_page.seo_title == "Old words" and marked_page.seo_description == "Old description"
    if "content" in payload:
        assert sent_parts(marked_page.content_json or {})["sections"] == sent_parts(payload["content"])["sections"]


@pytest.mark.parametrize("field", ["seo_title", "seo_description"])
@pytest.mark.parametrize("stored,submitted", [
    ("Old words", " \tOld words\n"), (" Old words\n", "Old words"),
    (None, None), (None, ""), (None, " \n\t"), ("", None), (" \n\t", None),
])
def test_review_comparison_trims_both_sides_and_equates_empty_with_none(db, sites, marked_page, field, stored, submitted):
    setattr(marked_page, field, stored)
    db.commit()
    other = "seo_description" if field == "seo_title" else "seo_title"
    old_other = getattr(marked_page, other)
    response = sites.landing.client.patch(f"{URL}/{marked_page.id}", json={field: submitted})
    assert response.status_code == 200, response.text
    db.refresh(marked_page)
    assert marked_page.seo_unchecked is True
    assert getattr(marked_page, field) == submitted
    assert getattr(marked_page, other) == old_other  # Omitted SEO stays untouched.


@pytest.mark.parametrize("payload", [
    {"seo_title": "New words"}, {"seo_description": "New description"},
    {"seo_title": None}, {"seo_description": " \n"},
    {"seo_title": "Old  words"}, {"seo_title": "old words"},
    {"seo_description": "Old  description"}, {"seo_description": "old description"},
    {"seo_title": "New words", "seo_checked": False},
    {"seo_checked": True},
    {"seo_title": "Old words", "seo_description": "Old description", "seo_checked": True},
])
def test_actual_title_description_changes_or_checked_acknowledgement_clear_mark(db, sites, marked_page, payload):
    response = sites.landing.client.patch(f"{URL}/{marked_page.id}", json=payload)
    assert response.status_code == 200, response.text
    db.refresh(marked_page)
    assert marked_page.seo_unchecked is False
    for field, old in (("seo_title", "Old words"), ("seo_description", "Old description")):
        assert getattr(marked_page, field) == payload.get(field, old)
    assert "seo_checked" not in marked_page.content_json
    assert sites.landing.client.get(f"{URL}/{marked_page.id}").json()["data"]["page"]["seo_unchecked"] is False


@pytest.mark.parametrize("payload,status", [
    ({"seo_checked": True, "seo_title": "x" * 1000}, 422),
    ({"seo_checked": True, "seo_title": "New words", "path": "/"}, 400),
    ({"seo_checked": True, "seo_description": "New description", "nav_parent_id": 999999}, 422),
    ({"seo_checked": True, "title": "Partial", "path": "/partial", "nav_parent_id": 999999}, 422),
    ({"seo_checked": True, "content": {"sections": []}}, 422),
    ({"seo_unchecked": False}, 422),
])
def test_invalid_saves_preserve_mark_and_metadata(db, sites, marked_page, payload, status):
    before = serialize_page_row(marked_page)
    response = sites.landing.client.patch(f"{URL}/{marked_page.id}", json=payload)
    assert response.status_code == status, response.text
    db.refresh(marked_page)
    assert marked_page.seo_unchecked is True
    assert serialize_page_row(marked_page) == before


def test_review_is_private_in_admin_detail_and_list_and_tenant_scoped(db, sites, marked_page):
    client = sites.landing.client
    identifier = marked_page.id
    assert client.get(URL).json()["data"]["items"][0]["seo_unchecked"] is True
    assert client.get(f"{URL}/{identifier}").json()["data"]["page"]["seo_unchecked"] is True
    assert sites.customer.client.get(URL).json()["data"]["items"] == []
    assert sites.customer.client.get(f"{URL}/{identifier}").status_code == 404
    for payload in ({"seo_title": "New words"}, {"seo_checked": True}):
        assert sites.customer.client.patch(f"{URL}/{identifier}", json=payload).status_code == 404
        db.refresh(marked_page)
        assert marked_page.seo_unchecked is True and marked_page.seo_title == "Old words"
    assert "seo_unchecked" not in serialize_page_row(marked_page)
    with use_site(marked_page.site_id):
        config = ensure_site_config_row(db)
        config.identity_json = {**config.identity_json, "page_design": "picture_first"}
        db.commit()
        exported = json.dumps(build_export_snapshot_db(db), default=str)
        assert "seo_unchecked" not in exported and "seo_checked" not in exported
    for url in ("/api/public/v1/pages", "/api/public/v1/pages/by-path?path=/review",
                "/internal/picture-first/pages?path=/review"):
        response = client.get(url)
        assert response.status_code == 200, response.text
        assert "seo_unchecked" not in response.text and "seo_checked" not in response.text


def test_handmade_page_stays_unmarked_and_creation_rejects_review_fields(db, sites):
    client = sites.landing.client
    response = client.post(URL, json=page_payload("/manual"))
    assert response.status_code == 201
    row = db.get(CmsPage, response.json()["data"]["page"]["id"])
    assert row is not None and row.seo_unchecked is False
    for payload in ({"seo_title": None}, {"seo_title": "New words"}, {"seo_description": "New description"},
                    {"seo_checked": True}, {"seo_checked": False}, {"title": "Edited heading"}):
        assert client.patch(f"{URL}/{row.id}", json=payload).status_code == 200
        db.refresh(row)
        assert row.seo_unchecked is False
    for extra in ({"seo_unchecked": True}, {"seo_checked": True}):
        assert client.post(URL, json={**page_payload("/illegal"), **extra}).status_code == 422
