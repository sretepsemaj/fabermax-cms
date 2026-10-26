# backend/app/api/exception_handlers.py

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import cast, get_args

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.errors import ApiException
from app.schemas.api_response import ApiAction, ApiErrorDetail, ApiResource
from app.services.errors import DomainError

logger = logging.getLogger(__name__)

# Routes are named "<resource>:<action>" (see tests/api/test_routers.py), so an
# error reports the same meta as that route's success response.
DEFAULT_ACTIONS: dict[str, ApiAction] = {
    "GET": "get",
    "POST": "create",
    "PUT": "update",
    "PATCH": "update",
    "DELETE": "delete",
}

HTTP_ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    413: "PAYLOAD_TOO_LARGE",
    415: "UNSUPPORTED_MEDIA_TYPE",
    429: "TOO_MANY_REQUESTS",
}


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ApiException, api_exception_handler)
    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)


def route_meta(request: Request) -> tuple[ApiResource, ApiAction]:
    """Resource and action of the matched route, or generic ones when none matched."""
    route = request.scope.get("route")
    resource, _, action = (getattr(route, "name", "") or "").partition(":")
    method_action = DEFAULT_ACTIONS.get(request.method, "get")
    if resource not in get_args(ApiResource) or action not in get_args(ApiAction):
        return "api", method_action
    if request.method not in getattr(route, "methods", set()):
        # Path matched but the method did not (405): keep the resource, report
        # what the client tried rather than the route's own action.
        return cast(ApiResource, resource), method_action
    return cast(ApiResource, resource), cast(ApiAction, action)


def _error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: list[ApiErrorDetail] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    resource, action = route_meta(request)
    exc = ApiException(
        status_code=status_code,
        resource=resource,
        action=action,
        code=code,
        message=message,
        details=details,
    )
    return JSONResponse(
        status_code=status_code,
        content=exc.response.model_dump(mode="json"),
        headers=headers,
    )


async def api_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, ApiException):
        raise exc

    return JSONResponse(
        status_code=exc.status_code,
        content=exc.response.model_dump(mode="json"),
    )


async def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, DomainError):
        raise exc

    return _error_response(
        request,
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        details=exc.details,
    )


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):
        raise exc

    # FastAPI's errors echo the submitted value ("input"), which can be a
    # password, so only location, message and type are returned.
    details = [
        ApiErrorDetail(
            loc=list(error.get("loc", ())),
            msg=str(error.get("msg", "")),
            type=str(error.get("type", "")),
        )
        for error in exc.errors()
    ]
    message = "Invalid input: " + "; ".join(
        f"{_field_name(detail.loc)}: {detail.msg}" for detail in details
    )
    return _error_response(
        request, status_code=422, code="VALIDATION_ERROR", message=message, details=details
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, StarletteHTTPException):
        raise exc

    code = HTTP_ERROR_CODES.get(exc.status_code, f"HTTP_{exc.status_code}")
    if isinstance(exc.detail, str) and exc.detail:
        message = exc.detail
    else:
        message = code.replace("_", " ").capitalize()
    return _error_response(
        request,
        status_code=exc.status_code,
        code=code,
        message=message,
        headers=exc.headers,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return _error_response(
        request,
        status_code=500,
        code="INTERNAL_ERROR",
        message="Something went wrong on the server. The details are in the server log.",
    )


def _field_name(loc: list[str | int]) -> str:
    # Drop the leading "body"/"query"/"path" so messages read as field names.
    parts = [str(part) for part in loc[1:]] or [str(part) for part in loc]
    return ".".join(parts) or "request"
