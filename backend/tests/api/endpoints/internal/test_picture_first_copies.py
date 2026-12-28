import pytest
from sqlalchemy import text

from app.main import app
from app.models import SiteDomain
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from tests.support.helpers.sites import on_site

URL = "/internal/picture-first/copies"


def set_design(db, site, value="picture_first"):
    with use_site(site.id):
        row = ensure_site_config_row(db)
        row.identity_json = {**row.identity_json, "page_design": value}
        db.commit()


def test_anonymous_roundtrip_replacement_tenant_and_registered_domain(client, db, sites):
    a, b = sites.landing.site, sites.customer.site
    for site in (a, b):
        set_design(db, site)
    db.add(SiteDomain(site_id=a.id, hostname="copies.example.test"))
    db.commit()
    assert client.get(URL, headers=on_site(a), params={"path": "/about"}).status_code == 404
    for site, html in [(a, "<p>café</p>"), (b, "Other"), (a, "Changed")]:
        assert client.put(URL, headers=on_site(site), json={"path": "/about", "html": html}).status_code == 200
        response = client.get(URL, headers=on_site(site), params={"path": "/about"})
        assert response.json()["html"] == html
        assert response.json()["drawn_at"].endswith(("Z", "+00:00"))
    for headers in [{"host": "copies.example.test"}, {"x-forwarded-host": "copies.example.test, proxy.invalid"}]:
        assert client.get(URL, headers=headers, params={"path": "/about"}).json()["html"] == "Changed"
    assert client.get(URL, headers=on_site(b), params={"path": "/about"}).json()["html"] == "Other"


@pytest.mark.parametrize("path", ["relative", "//external/x", "https://external/x", "/x?q=1", "/x#f", "/x\\y", "/../x", "/x/./y", "/x\ny", "/x\x00y", "/%2e%2e/x", "/%252e%252e/x", "/%2fexternal", "/x%3fq", "/x%5cy"])
def test_unsafe_paths_refused_on_both_methods(client, db, sites, path):
    site = sites.landing.site
    set_design(db, site)
    for response in [client.put(URL, headers=on_site(site), json={"path": path, "html": "Hi"}), client.get(URL, headers=on_site(site), params={"path": path})]:
        assert response.status_code == 422
    assert db.execute(text("SELECT count(*) FROM picture_first_page_copies")).scalar_one() == 0


@pytest.mark.parametrize("body", [{"path": "/", "html": 1}, {"path": 1, "html": "Hi"}, {"path": "/", "html": "Hi", "extra": True}, {"path": "/"}, {"path": "/", "html": "é" * (3 * 1024 * 1024)}])
def test_strict_body_and_utf8_byte_limit(client, db, sites, body):
    site = sites.landing.site
    set_design(db, site)
    assert client.put(URL, headers=on_site(site), json=body).status_code == 422
    assert client.get(URL, headers=on_site(site), params={"path": "/", "extra": "no"}).status_code == 422


def test_design_independent_but_unknown_hosts_refused_and_no_api_routes(client, db, sites):
    site = sites.landing.site
    for design in ["classic", None, "unknown"]:
        set_design(db, site, design)
        assert client.put(URL, headers=on_site(site), json={"path": "/", "html": "Hi"}).status_code == 200
        assert client.get(URL, headers=on_site(site), params={"path": "/"}).json()['html'] == 'Hi'
    set_design(db, site)
    for host in ["unserved.invalid", "no-such-copy-site.localhost"]:
        headers = {"x-forwarded-host": host}
        assert client.put(URL, headers=headers, json={"path": "/", "html": "Hi"}).status_code == 404
        assert client.get(URL, headers=headers, params={"path": "/"}).status_code == 404
    for prefix in ["/api", "/api/internal", "/api/public/v1"]:
        assert client.put(prefix + "/picture-first/copies", json={"path": "/", "html": "Hi"}).status_code == 404
        assert client.get(prefix + "/picture-first/copies", params={"path": "/"}).status_code == 404
    assert not any(getattr(route, "path", "").startswith("/api/") and "picture-first/copies" in getattr(route, "path", "") for route in app.routes)
