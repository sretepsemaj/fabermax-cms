from __future__ import annotations

from typing import Any

from app.core.logging import append_orion_runtime_event
from app.schemas.orion import OrionSiteDecision
from app.services.orion.text import string_value


def log_site_config_decide_payload(
    *,
    message: str,
    card_key: str | None,
    current_card_draft: dict[str, object] | None,
    saved_card_values: dict[str, object] | None,
    model_input: dict[str, object],
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    try:
        append_orion_runtime_event(
            domain="site_config",
            flow="setup",
            step="decide",
            layer="payload",
            event_type="decide.payload.service",
            card_key=card_key,
            request_id=request_id,
            workflow_id=workflow_id,
            input_data={
                "message": message,
                "card_key": card_key,
                "current_card_draft": current_card_draft,
                "saved_card_values": saved_card_values,
            },
            context={
                "task": model_input.get("task"),
            },
            output_data={
                "model_input": model_input,
            },
        )
    except Exception:  # noqa: BLE001 - best-effort telemetry must not interrupt a request.
        return



def log_site_config_decide_event(
    *,
    message: str,
    card_key: str | None,
    current_card_draft: dict[str, object] | None,
    saved_card_values: dict[str, object] | None,
    model_input: dict[str, object],
    model_result: Any,
    decision: OrionSiteDecision,
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    available_cards = model_input.get("available_cards")
    available_card_keys: list[str] = []
    if isinstance(available_cards, list):
        for item in available_cards:
            if isinstance(item, dict):
                card_value = string_value(item.get("card_key"))
                if card_value:
                    available_card_keys.append(card_value)

    current_location = model_input.get("current_location")
    compact_location = current_location if isinstance(current_location, dict) else {}

    try:
        append_orion_runtime_event(
            domain="site_config",
            flow="setup",
            step="decide",
            layer="service",
            event_type="decide.service.response",
            card_key=decision.card_key,
            request_id=request_id,
            workflow_id=workflow_id,
            input_data={
                "message": message,
                "card_key": card_key,
                "current_card_draft": current_card_draft,
                "saved_card_values": saved_card_values,
            },
            context={
                "task": model_input.get("task"),
                "active_card_key": decision.card_key,
                "available_card_keys": available_card_keys,
                "current_location": compact_location,
            },
            output_data={
                "decision": decision,
                "raw_model_output": model_result.output,
                "model_status": model_result.status,
            },
            model={
                "provider": model_result.provider,
                "name": model_result.model,
            },
            metrics={
                "input_tokens": model_result.usage.get("input_tokens", 0),
                "output_tokens": model_result.usage.get("output_tokens", 0),
                "usage": model_result.usage,
            },
            error={"message": model_result.error} if model_result.error else None,
        )
    except Exception:  # noqa: BLE001 - do not recursively report through a failed log sink.
        return
