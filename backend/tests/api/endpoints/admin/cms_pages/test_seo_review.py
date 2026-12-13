from __future__ import annotations

import json

from app.models import CmsPage
from app.services.cms_pages._serializers import serialize_page_row
from app.services.export.snapshot import build_export_snapshot_db
from app.services.sites.context import use_site
from tests.support.payloads.cms_pages import page_payload

URL = "/api/admin/v1/pages"


def test_review_is_private_tenant_scoped_and_cleared_only_by_valid_explicit_seo(db, sites):
    client = sites.landing.client
    response = client.post(URL, json={**page_payload("/review"), "published": True, "seo_title": "Old words", "seo_description": None})
    assert response.status_code == 201
    identifier = response.json()["data"]["page"]["id"]
    row = db.get(CmsPage, identifier)
    assert row.seo_unchecked is False
    assert client.post(URL, json={**page_payload("/illegal"), "seo_unchecked": True}).status_code == 422
    row.seo_unchecked = True
    db.commit()
    assert client.get(URL).json()["data"]["items"][0]["seo_unchecked"] is True
    assert sites.customer.client.get(URL).json()["data"]["items"] == []
    assert sites.customer.client.patch(f"{URL}/{identifier}", json={"seo_title": "Old words"}).status_code == 404
    for payload, status in [({"title": "Changed heading"}, 200), ({"seo_title": "x" * 1000}, 422),
                            ({"seo_title": "New words", "path": "/"}, 400),
                            ({"seo_description": "New description", "nav_parent_id": 999999}, 422)]:
        assert client.patch(f"{URL}/{identifier}", json=payload).status_code == status
        db.refresh(row)
        assert row.seo_unchecked is True and row.seo_title == "Old words" and row.seo_description is None
    for payload in ({"seo_title": "Old words"}, {"seo_description": None}):
        assert client.patch(f"{URL}/{identifier}", json=payload).status_code == 200
        db.refresh(row)
        assert row.seo_unchecked is False
        row.seo_unchecked = True
        db.commit()
    assert "seo_unchecked" not in serialize_page_row(row)
    for url in ("/api/public/v1/pages", "/api/public/v1/pages/by-path?path=/review"):
        response = client.get(url)
        assert response.status_code == 200
        assert "seo_unchecked" not in response.text
    with use_site(row.site_id):
        assert "seo_unchecked" not in json.dumps(build_export_snapshot_db(db), default=str)
