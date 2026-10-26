from __future__ import annotations

from app.schemas.api_response import ApiErrorDetail


class DomainError(Exception):
    """A rule a service enforces, reported to the client with a stable code.

    Services raise it instead of fastapi.HTTPException, so they stay free of
    HTTP; the API layer turns it into the error envelope for whichever route
    was called. Subclass it per domain for codes and statuses.
    """

    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int = 400,
        details: list[ApiErrorDetail] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        # Per-field problems, in the same shape as request validation errors.
        self.details = details
