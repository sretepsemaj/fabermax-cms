from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any, get_args

import pytest
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute
from pydantic import BaseModel

from app.api.deps import (
    bind_admin_site,
    bind_public_site,
    bind_site_for_member,
    require_admin_user,
)
from app.main import app
from app.schemas.api_response import ApiAction, ApiResource

PROTECTED_PREFIXES = ("/api/admin/", "/api/orion/")

# Routes under a protected prefix that must work without a session.
ANONYMOUS_ALLOWED = {
    ("POST", "/api/admin/v1/auth/login"),
    ("POST", "/api/admin/v1/auth/signup"),
    ("POST", "/api/admin/v1/auth/logout"),
    # The login page loads its translated admin UI copy before sign-in.
    ("GET", "/api/admin/v1/i18n"),
    # A site's own address exchanges a handoff code for a session.
    ("POST", "/api/admin/v1/auth/handoff/redeem"),
}


# Routes that need a session but no site: they answer the same on every
# address, such as the login page on cms.fabermax.com asking who is logged in.
SESSION_ONLY = {
    ("GET", "/api/admin/v1/auth/me"),
    # After login on cms.fabermax.com: which sites, and the way onto one.
    ("GET", "/api/admin/v1/auth/sites"),
    ("POST", "/api/admin/v1/auth/handoff"),
    # From the site list, FaberMax only: the service refuses anyone but an operator.
    ("PUT", "/api/admin/v1/sites/{slug}/stage"),
    ("POST", "/api/admin/v1/sites/{slug}/demo-link"),
}


def _routes() -> list[APIRoute]:
    return [route for route in app.routes if isinstance(route, APIRoute)]


def _route_keys(route: APIRoute) -> Iterator[tuple[str, str]]:
    for method in sorted(route.methods):
        yield method, route.path


def _dependency_calls(dependant: Dependant) -> Iterator[Callable[..., Any] | None]:
    for dependency in dependant.dependencies:
        yield dependency.call
        yield from _dependency_calls(dependency)


PROTECTED_ROUTES = [
    pytest.param(route, id=f"{method} {path}")
    for route in _routes()
    if route.path.startswith(PROTECTED_PREFIXES)
    for method, path in _route_keys(route)
    if (method, path) not in ANONYMOUS_ALLOWED | SESSION_ONLY
]


@pytest.mark.parametrize("route", PROTECTED_ROUTES)
def test_admin_and_orion_routes_require_access_to_the_site(route: APIRoute) -> None:
    # Inspects the dependency tree instead of calling the route, so routes with
    # side effects such as export publish never run. bind_admin_site requires
    # a session, checks the user may open the site and binds it for services.
    calls = set(_dependency_calls(route.dependant))

    assert bind_admin_site in calls, f"{route.path} does not check access to the site"


@pytest.mark.parametrize("key", sorted(SESSION_ONLY))
def test_session_only_routes_require_a_session(key: tuple[str, str]) -> None:
    route = next(route for route in _routes() if key in set(_route_keys(route)))

    assert require_admin_user in set(_dependency_calls(route.dependant))


# Public routes that read the FaberMax site on every address instead of the
# address's site: the look of login, signup and the admin (DES-APP-1).
DEFAULT_SITE_ROUTES = {("GET", "/api/public/v1/app-look")}

PUBLIC_ROUTES = [
    pytest.param(route, id=f"{','.join(sorted(route.methods))} {route.path}")
    for route in _routes()
    if route.path.startswith("/api/public/")
    and not set(_route_keys(route)) & DEFAULT_SITE_ROUTES
]


@pytest.mark.parametrize("route", PUBLIC_ROUTES)
def test_public_routes_work_on_the_site_their_address_names(route: APIRoute) -> None:
    calls = set(_dependency_calls(route.dependant))

    assert bind_public_site in calls, f"{route.path} does not pick its site from the address"


@pytest.mark.parametrize("key", sorted(DEFAULT_SITE_ROUTES))
def test_default_site_routes_never_follow_the_address(key: tuple[str, str]) -> None:
    route = next(route for route in _routes() if key in set(_route_keys(route)))

    assert bind_public_site not in set(_dependency_calls(route.dependant))
    assert route.methods == {"GET"}


def test_public_route_list_is_not_empty() -> None:
    assert len(PUBLIC_ROUTES) >= 9


def test_admin_messages_use_the_members_site() -> None:
    # Works before login, but a logged-in member reads their own site's language.
    route = next(route for route in _routes() if ("GET", "/api/admin/v1/i18n") in set(_route_keys(route)))

    assert bind_site_for_member in set(_dependency_calls(route.dependant))


def test_anonymous_allowed_routes_exist() -> None:
    existing = {key for route in _routes() for key in _route_keys(route)}

    assert ANONYMOUS_ALLOWED <= existing, ANONYMOUS_ALLOWED - existing


def test_protected_route_list_is_not_empty() -> None:
    assert len(PROTECTED_ROUTES) > 40


API_ROUTES = [
    pytest.param(route, id=f"{','.join(sorted(route.methods))} {route.path}")
    for route in _routes()
    if route.path.startswith("/api/")
]


@pytest.mark.parametrize("route", API_ROUTES)
def test_api_routes_are_named_resource_and_action(route: APIRoute) -> None:
    # Error responses read this name to report the same meta as the route's
    # success response; see app/api/exception_handlers.py.
    resource, separator, action = route.name.partition(":")

    assert separator, f"{route.path} needs name='<resource>:<action>', got {route.name!r}"
    assert resource in get_args(ApiResource), f"{route.path}: unknown resource {resource!r}"
    assert action in get_args(ApiAction), f"{route.path}: unknown action {action!r}"


def _body_models(dependant: Dependant) -> Iterator[type]:
    for param in dependant.body_params:
        annotation = param.field_info.annotation
        if isinstance(annotation, type) and issubclass(annotation, BaseModel):
            yield annotation
    for dependency in dependant.dependencies:
        yield from _body_models(dependency)


# Orion's agent request shapes are tightened later (schema audit A31).
STRICT_BODY_ROUTES = [
    pytest.param(route, model, id=f"{model.__name__} {route.path}")
    for route in _routes()
    if route.path.startswith("/api/") and not route.path.startswith("/api/orion/")
    for model in _body_models(route.dependant)
]


@pytest.mark.parametrize(("route", "model"), STRICT_BODY_ROUTES)
def test_json_request_bodies_reject_unknown_fields(route: APIRoute, model: type[BaseModel]) -> None:
    assert model.model_config.get("extra") == "forbid", (
        f"{model.__name__} ({route.path}) must set model_config = ConfigDict(extra='forbid')"
    )


def test_strict_body_list_covers_login() -> None:
    names = {
        model.__name__
        for route in _routes()
        if route.path.startswith("/api/")
        for model in _body_models(route.dependant)
    }

    assert {"AdminLoginRequest", "AdminSignupRequest", "SiteConfigUpdate"} <= names
