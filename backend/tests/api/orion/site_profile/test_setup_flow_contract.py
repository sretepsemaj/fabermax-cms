from __future__ import annotations

from app.api.endpoints.orion import site_profile as site_profile_endpoint
from app.services.orion import site_profile as site_profile_service


def test_setup_flow_endpoint_surface_matches_site_profile_workflow() -> None:
    paths = {
        path
        for route in site_profile_endpoint.router.routes
        for path in [getattr(route, "path", None)]
        if isinstance(path, str)
    }

    assert {"/context", "/decide", "/proposal", "/save-post"}.issubset(paths)


def test_setup_flow_service_exports_match_setup_owned_operations() -> None:
    assert hasattr(site_profile_service, "decide_site_profile_route")
    assert hasattr(site_profile_service, "get_site_profile_context")
    assert hasattr(site_profile_service, "propose_site_profile_post")
    assert hasattr(site_profile_service, "propose_site_profile_from_summary")
    assert hasattr(site_profile_service, "apply_site_profile_proposal")
