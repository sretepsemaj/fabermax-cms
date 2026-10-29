"""Build a section: call the model, check its answer, try once more with the reason if refused.

Nothing is saved here. The caller shows the section, and adds it to a page
only when someone keeps it (agents propose, people approve).
"""
from __future__ import annotations

import time
import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.core import config
from app.services.orion.model import OrionModelResult, run_orion_json_model

from .checks import Refused, checked_section
from .context import build_model_input
from .contract import RESPONSE_SCHEMA, SYSTEM_PROMPT
from .logging import log_attempt
from .request import SectionBuild, SectionRequest

MAX_ATTEMPTS = 2


def build_section(db: Session, request: SectionRequest) -> SectionBuild:
    model_input = build_model_input(db, request)
    image_paths = {image["path"] for image in model_input["content"]["images"]}
    section_id = f"sec_{uuid.uuid4().hex[:10]}"
    request_id = f"req_{uuid.uuid4().hex}"
    build = SectionBuild(status="unavailable", model=config.ORION_SECTION_BUILDER_MODEL)
    for attempt in range(1, MAX_ATTEMPTS + 1):
        started = time.monotonic()
        result = _call(model_input)
        seconds = time.monotonic() - started
        _count(build, result, seconds)
        build.attempts = attempt
        if result.status != "completed" or not result.output:
            problem = result.error or f"the model gave no answer ({result.status})"
            build.status = "unavailable"
            build.problems.append(problem)
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome="unavailable", problem=problem, seconds=seconds)
            return build
        try:
            build.section = checked_section(result.output, section_id=section_id, image_paths=image_paths)
        except Refused as exc:
            build.status = "refused"
            build.problems.append(str(exc))
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome="refused", problem=str(exc), seconds=seconds)
            model_input = {**model_input, "previous_attempt": _previous(result.output, str(exc))}
            continue
        build.status = "built"
        build.description = str(result.output.get("description") or "")
        build.tags = [str(tag) for tag in result.output.get("tags") or []][:6]
        build.notes = str(result.output.get("notes") or "")
        log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                    outcome="built", problem="", seconds=seconds)
        return build
    return build


def _call(model_input: dict[str, Any]) -> OrionModelResult:
    return run_orion_json_model(
        model_input=model_input,
        response_name="orion_section",
        json_schema=RESPONSE_SCHEMA,
        system_prompt=SYSTEM_PROMPT,
        model=config.ORION_SECTION_BUILDER_MODEL,
        max_output_tokens=config.ORION_SECTION_BUILDER_MAX_OUTPUT_TOKENS,
        timeout_seconds=config.ORION_SECTION_BUILDER_TIMEOUT_SECONDS,
    )


def _count(build: SectionBuild, result: OrionModelResult, seconds: float) -> None:
    usage = result.usage
    details = usage.get("input_tokens_details")
    build.input_tokens += int(usage.get("input_tokens") or 0)
    build.output_tokens += int(usage.get("output_tokens") or 0)
    build.cached_tokens += int(details.get("cached_tokens") or 0) if isinstance(details, dict) else 0
    build.seconds += seconds


def _previous(answer: dict[str, Any], problem: str) -> dict[str, Any]:
    return {key: answer.get(key, "") for key in ("source", "css", "values_json")} | {"refused_because": problem}
