"""One runtime event per model call, so what each request costs is known from the first one."""
from __future__ import annotations

from typing import Any

from app.core.logging import append_orion_runtime_event
from app.services.orion.model import OrionModelResult


def log_attempt(
    *,
    request_id: str,
    attempt: int,
    model_input: dict[str, Any],
    result: OrionModelResult,
    outcome: str,
    problem: str,
    seconds: float,
) -> None:
    try:
        append_orion_runtime_event(
            domain="pages",
            flow="interpreter",
            step="ask",
            layer="service",
            event_type="interpreter.attempt",
            status="ok" if outcome in ("change", "question", "design", "elsewhere") else "error",
            request_id=request_id,
            input_data={"model_input": model_input},
            output_data={"answer": result.output, "outcome": outcome, "model_status": result.status},
            context={"attempt": attempt, "page": model_input.get("page", {}).get("path")},
            model={"provider": result.provider, "name": result.model},
            metrics={
                "input_tokens": result.usage.get("input_tokens", 0),
                "output_tokens": result.usage.get("output_tokens", 0),
                "seconds": round(seconds, 2),
                "usage": result.usage,
            },
            error={"message": problem or result.error} if (problem or result.error) else None,
        )
    except Exception:  # noqa: BLE001 - best-effort telemetry must not interrupt a request.
        return
