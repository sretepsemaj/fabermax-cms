"""A stubbed Orion model answer for Orion service and API tests."""
from __future__ import annotations

from typing import Any

from app.services.orion.model import OrionModelResult


def model_result(output: dict[str, Any] | None, *, status: str = "completed", tokens: int = 100) -> OrionModelResult:
    return OrionModelResult(
        provider="openai",
        model="gpt-test",
        status=status,
        output=output,
        usage={"input_tokens": tokens, "output_tokens": tokens // 2, "input_tokens_details": {"cached_tokens": 10}},
    )
