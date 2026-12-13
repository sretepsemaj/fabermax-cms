import pytest

from app.main import app
from app.models import CmsPage, SiteDomain
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from tests.support.helpers.sites import on_site

URL = "/internal/picture-first/pages"


def opt_in(db, site, design="picture_first"):
    with use_site(site.id):
        config = ensure_site_config_row(db)
        config.identity_json = {**config.identity_json, "page_design": design}
        db.commit()


def test_real_public_list_omits_drafts_but_internal_projection_reserves_only_requested_address(client, db, sites):
    a, b = sites.landing.site, sites.customer.site
    for site in (a, b):
        opt_in(db, site)
    path = "/pictures/group/work"
    draft = CmsPage(site_id=a.id, path=path, title="PRIVATE title", template="content", published=False,
                    nav_label="PRIVATE navigation", content_json={"private": "PRIVATE content"})
    published = CmsPage(site_id=a.id, path="/published-test", title="Visible", template="content", published=True, content_json={})
    db.add_all([draft, published, SiteDomain(site_id=a.id, hostname="reserved.example.test")])
    db.commit()
    stale = {"path": path, "html": "Old picture copy"}
    assert client.put("/internal/picture-first/copies", headers=on_site(a), json=stale).status_code == 200
    public = client.get("/api/public/v1/pages", headers=on_site(a))
    assert public.status_code == 200
    public_pages = public.json()["data"]["items"]
    assert path not in [page["path"] for page in public_pages]
    assert client.get("/api/public/v1/pages/by-path", headers=on_site(a), params={"path": path}).status_code == 404

    for headers in [on_site(a), {"host": "reserved.example.test"}, {"x-forwarded-host": "reserved.example.test, proxy.invalid"}]:
        response = client.get(URL, headers=headers, params={"path": path})
        assert response.status_code == 200
        assert response.json() == {"items": public_pages, "unpublished": True}
        assert "PRIVATE" not in response.text
    other = client.get(URL, headers=on_site(b), params={"path": path})
    assert other.status_code == 200
    assert other.json()["unpublished"] is False
    assert published.id not in [page["id"] for page in other.json()["items"]]
    assert client.get(URL, headers=on_site(a), params={"path": "/never-existing"}).json()["unpublished"] is False
    assert client.get(URL, headers=on_site(a), params={"path": published.path}).json()["unpublished"] is False
    db.delete(draft)
    db.commit()
    assert client.get(URL, headers=on_site(a), params={"path": path}).json()["unpublished"] is False


@pytest.mark.parametrize("query", [{}, {"path": "relative"}, {"path": "//evil.test"}, {"path": "/../draft"}, {"path": "/%252e%252e/draft"}, {"path": "/x?y"}, {"path": "/", "extra": "no"}])
def test_internal_page_projection_uses_strict_path_schema(client, db, sites, query):
    site = sites.landing.site
    opt_in(db, site)
    assert client.get(URL, headers=on_site(site), params=query).status_code == 422


def test_internal_page_projection_rejects_unknown_hosts_and_designs_and_has_no_api_route(client, db, sites):
    site = sites.landing.site
    for design in [None, "classic", "unknown"]:
        opt_in(db, site, design)
        assert client.get(URL, headers=on_site(site), params={"path": "/"}).status_code == 404
    opt_in(db, site)
    for host in ["unserved.invalid", "unknown-reservation.localhost"]:
        assert client.get(URL, headers={"x-forwarded-host": host}, params={"path": "/"}).status_code == 404
    for prefix in ["/api", "/api/internal", "/api/public/v1"]:
        assert client.get(prefix + "/picture-first/pages", params={"path": "/"}).status_code == 404
    assert not any(getattr(route, "path", "").startswith("/api/") and "picture-first/pages" in getattr(route, "path", "") for route in app.routes)
