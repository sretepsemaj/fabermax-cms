from __future__ import annotations

from app.api.endpoints.orion import site_config as site_config_endpoint
from app.services.orion import site_config as site_config_service


def test_setup_flow_endpoint_surface_is_proposal_only() -> None:
    paths = {
        path
        for route in site_config_endpoint.router.routes
        for path in [getattr(route, "path", None)]
        if isinstance(path, str)
    }

    assert paths == {"/context", "/decide", "/proposal"}


def test_setup_flow_service_exports_exclude_patch_helpers() -> None:
    assert not hasattr(site_config_service, "apply_site_config_proposal")
    assert not hasattr(site_config_service, "apply_site_patch_proposal")
    assert not hasattr(site_config_service, "propose_site_config_patch")
    assert not hasattr(site_config_service, "propose_site_patch")
