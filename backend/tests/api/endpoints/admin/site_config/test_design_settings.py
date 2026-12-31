"""DES_SET_1 / DES_SET_2 identity persistence and validation; DES-ONE-5: no page design choice."""
from copy import deepcopy

import pytest
from sqlalchemy import select

from app.models import SiteConfig

URL = "/api/admin/v1/site-config"


@pytest.mark.parametrize("method", ["put", "patch"])
def test_DES_SET_1_DES_SET_2_writes(admin_client, db, method):
    send = getattr(admin_client, method)
    response = send(URL, json={"identity": {"tagline": "  Artist  "}})
    assert response.status_code == 200
    identity = response.json()["data"]["identity"]
    assert "page_design" not in identity
    assert identity["tagline"] == "Artist"
    for patch in [{"identity": {"site_name": "Renamed"}}, {"seo_defaults": {"description": "SEO"}}]:
        result = admin_client.patch(URL, json=patch).json()["data"]["identity"]
        assert "page_design" not in result
        assert result["tagline"] == "Artist"
    db.expire_all()
    row = db.execute(select(SiteConfig)).scalar_one()
    before = deepcopy(row.identity_json)
    assert "page_design" not in before
    assert before["tagline"] == "Artist"
    public = admin_client.get("/api/public/v1/site-config").json()["data"]["identity"]
    assert "page_design" not in public
    assert public["tagline"] == "Artist"
    bad_values = [{"page_design": "picture_first"}, {"page_design": "classic"}, {"page_design": None},
                  {"tagline": 12}, {"tagline": "x" * 121}, {"unknown": True}]
    for bad in bad_values:
        assert send(URL, json={"identity": bad}).status_code == 422
        db.refresh(row)
        assert row.identity_json == before
    for value, expected in [("  " + "x" * 120, "x" * 120), (" \t", None), (None, None)]:
        result = send(URL, json={"identity": {"tagline": value}})
        assert result.status_code == 200
        assert result.json()["data"]["identity"]["tagline"] == expected
    result = admin_client.put(URL, json={"identity": {"site_name": "Replacement"}})
    assert "page_design" not in result.json()["data"]["identity"]
    assert result.json()["data"]["identity"]["tagline"] is None


def test_DES_SET_1_DES_SET_2_public_defaults(client):
    identity = client.get("/api/public/v1/site-config").json()["data"]["identity"]
    assert "page_design" not in identity
    assert identity["tagline"] is None
