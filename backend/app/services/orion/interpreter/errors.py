from __future__ import annotations

from app.services.errors import DomainError


class InterpreterError(DomainError):
    """Orion cannot be asked about this page."""


def operator_only() -> InterpreterError:
    return InterpreterError(
        code="ORION_INTERPRETER_OPERATOR_ONLY",
        message="Asking Orion about a page is open to FaberMax operators for now",
        status_code=403,
    )
