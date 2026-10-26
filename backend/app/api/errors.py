# backend/app/api/errors.py

from __future__ import annotations

from app.schemas.api_response import (
    ApiAction,
    ApiError,
    ApiErrorDetail,
    ApiMeta,
    ApiResource,
    ApiResponse,
)


class ApiException(Exception):
    def __init__(
        self,
        *,
        status_code: int,
        resource: ApiResource,
        action: ApiAction,
        code: str,
        message: str,
        details: list[ApiErrorDetail] | None = None,
    ) -> None:
        self.status_code = status_code
        self.response = ApiResponse(
            ok=False,
            data=None,
            meta=ApiMeta(
                resource=resource,
                action=action,
            ),
            error=ApiError(
                code=code,
                message=message,
                details=details,
            ),
        )
