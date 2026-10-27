from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from pydantic import BaseModel

REPO_ROOT = Path(__file__).resolve().parents[3]
# CMS_RUNTIME_LOG_DIR moves the logs, as the tests do; see tests/conftest.py.
RUNTIME_LOG_ROOT = Path(os.getenv("CMS_RUNTIME_LOG_DIR") or REPO_ROOT / "logs" / "runtime")


def _json_safe(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _event_timestamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def append_orion_runtime_event(
    *,
    domain: str,
    flow: str,
    step: str,
    layer: str | None = None,
    event_type: str,
    input_data: dict[str, Any],
    output_data: dict[str, Any],
    status: str = "ok",
    source: str = "backend",
    card_key: str | None = None,
    workflow_id: str | None = None,
    request_id: str | None = None,
    thread_id: str | None = None,
    parent_event_id: str | None = None,
    context: dict[str, Any] | None = None,
    model: dict[str, Any] | None = None,
    metrics: dict[str, Any] | None = None,
    error: dict[str, Any] | None = None,
) -> None:
    # Imported here: the sites service imports the models, which must not
    # depend on this module.
    from app.services.sites.context import bound_site_id

    # One customer's Orion conversations never share a file with another's.
    site_id = bound_site_id()
    event_id = f"evt_{uuid4().hex}"
    resolved_request_id = request_id or f"req_{uuid4().hex}"
    event = {
        "event_version": 1,
        "event_type": event_type,
        "site_id": site_id,
        "timestamp": _event_timestamp(),
        "status": status,
        "source": source,
        "domain": domain,
        "flow": flow,
        "step": step,
        "event_id": event_id,
        "request_id": resolved_request_id,
        "workflow_id": workflow_id,
        "thread_id": thread_id,
        "parent_event_id": parent_event_id,
        "card_key": card_key,
        "model": _json_safe(model or {}),
        "metrics": _json_safe(metrics or {}),
        "input": _json_safe(input_data),
        "context": _json_safe(context or {}),
        "output": _json_safe(output_data),
        "error": _json_safe(error),
    }

    site_dir = str(site_id) if site_id is not None else "none"
    log_dir = RUNTIME_LOG_ROOT / "orion" / "sites" / site_dir / domain / flow / step
    if layer:
        log_dir = log_dir / layer
    log_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{datetime.now(UTC).date().isoformat()}.jsonl"
    log_path = log_dir / filename
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True))
        handle.write("\n")
