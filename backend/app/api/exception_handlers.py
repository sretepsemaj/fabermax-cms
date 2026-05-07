# backend/app/api/exception_handlers.py

from __future__ import annotations

from fastapi import Request
from fastapi.responses import JSONResponse

from app.api.errors import ApiException


async def api_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    if not isinstance(exc, ApiException):
        raise exc

    return JSONResponse(
        status_code=exc.status_code,
        content=exc.response.model_dump(mode="json"),
    )
