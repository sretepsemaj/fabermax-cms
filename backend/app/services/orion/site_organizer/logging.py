"""One runtime event per model call, so what organizing a site costs is known from the first one."""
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
            domain="site_import",
            flow="import_organizer",
            step="organize",
            layer="service",
            event_type="import_organizer.attempt",
            status="ok" if outcome == "organized" else "error",
            request_id=request_id,
            input_data={"model_input": model_input},
            output_data={"answer": result.output, "outcome": outcome, "model_status": result.status},
            context={"attempt": attempt, "site": model_input.get("site", {}).get("name")},
            model={"provider": result.provider, "name": result.model},
            metrics={
                "input_tokens": result.usage.get("input_tokens", 0),
                "output_tokens": result.usage.get("output_tokens", 0),
                "seconds": round(seconds, 2),
                "usage": result.usage,
            },
            error={"message": problem or result.error} if (problem or result.error) else None,
        )
    except Exception:  # noqa: BLE001 - best-effort telemetry must not interrupt an import.
        return
