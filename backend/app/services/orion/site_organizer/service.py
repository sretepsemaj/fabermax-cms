"""Organize an import: call the model, check its outline, try once more with the reason if refused.

Nothing is written here. The caller shows the plan and saves the outline;
the site changes only when someone applies it (agents propose, people approve).
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Literal

from app.cms.starters import SiteStarter
from app.core import config
from app.schemas.site_import import ImportPlan
from app.services.orion.model import OrionModelResult, run_orion_json_model
from app.services.site_import.apply.outline import (
    CollectionTarget,
    OutlineRefused,
    build_outlined_spec,
)
from app.services.site_import.apply.specs import ApplySpec

from .context import build_model_input
from .contract import RESPONSE_SCHEMA, SYSTEM_PROMPT
from .logging import log_attempt

# A plan for a whole site has many parts to get right; each attempt is told every problem found.
MAX_ATTEMPTS = 3


@dataclass
class Organized:
    # organized: outline and spec are ready to review and apply; refused: the outline failed
    # the checks twice; unavailable: the model could not be called (off, no key, an error).
    status: Literal["organized", "refused", "unavailable"]
    model: str
    outline: dict[str, Any] | None = None
    spec: ApplySpec | None = None
    attempts: int = 0
    problems: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    seconds: float = 0.0


def organize_import(
    plan: ImportPlan, starter: SiteStarter, target: CollectionTarget, *, site_name: str, contact_email: str | None,
) -> Organized:
    model_input = build_model_input(plan, starter, target, site_name=site_name, contact_email=contact_email)
    request_id = f"req_{uuid.uuid4().hex}"
    organized = Organized(status="unavailable", model=config.ORION_ORGANIZER_MODEL)
    for attempt in range(1, MAX_ATTEMPTS + 1):
        started = time.monotonic()
        result = _call(model_input)
        seconds = time.monotonic() - started
        _count(organized, result, seconds)
        organized.attempts = attempt
        if result.status != "completed" or not result.output:
            problem = result.error or f"the model gave no answer ({result.status})"
            organized.status = "unavailable"
            organized.problems.append(problem)
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome="unavailable", problem=problem, seconds=seconds)
            return organized
        organized.outline = result.output
        try:
            organized.spec = build_outlined_spec(plan, result.output, starter, target, site_name=site_name)
        except OutlineRefused as exc:
            organized.status = "refused"
            organized.problems.append(str(exc))
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome="refused", problem=str(exc), seconds=seconds)
            model_input = {**model_input, "previous_attempt": {"outline": result.output, "refused_because": str(exc)}}
            continue
        organized.status = "organized"
        log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                    outcome="organized", problem="", seconds=seconds)
        return organized
    return organized


def _call(model_input: dict[str, Any]) -> OrionModelResult:
    return run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_outline",
        json_schema=RESPONSE_SCHEMA,
        system_prompt=SYSTEM_PROMPT,
        model=config.ORION_ORGANIZER_MODEL,
        max_output_tokens=config.ORION_ORGANIZER_MAX_OUTPUT_TOKENS,
        timeout_seconds=config.ORION_ORGANIZER_TIMEOUT_SECONDS,
    )


def _count(organized: Organized, result: OrionModelResult, seconds: float) -> None:
    usage = result.usage
    details = usage.get("input_tokens_details")
    organized.input_tokens += int(usage.get("input_tokens") or 0)
    organized.output_tokens += int(usage.get("output_tokens") or 0)
    organized.cached_tokens += int(details.get("cached_tokens") or 0) if isinstance(details, dict) else 0
    organized.seconds += seconds
