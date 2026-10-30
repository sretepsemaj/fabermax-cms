"""Ask Orion about a page: call the model, carry out its answer, try once more with the reasons if refused.

Nothing is saved here. The editor shows the page's new sections unsaved;
saving the page keeps them (agents propose, people approve).
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Literal

from sqlalchemy.orm import Session

from app.core import config
from app.services.orion.help.guide import SCREENS
from app.services.orion.model import OrionModelResult, run_orion_json_model

from .changes import Refused, apply_answer
from .context import PageRequest, build_model_input
from .contract import RESPONSE_SCHEMA, SYSTEM_PROMPT
from .logging import log_attempt

MAX_ATTEMPTS = 2


@dataclass
class PageAnswer:
    # change: sections is the page after the change; question: Orion asks one thing first;
    # design: no template can do it; elsewhere: it is done on another screen (link, link_label);
    # refused: the answer failed the checks twice;
    # unavailable: the model could not be called (off, no key, an error).
    status: Literal["change", "question", "design", "elsewhere", "refused", "unavailable"]
    model: str
    sections: list[dict[str, Any]] | None = None
    summary: str = ""
    question: str = ""
    changes: list[str] = field(default_factory=list)
    link: str | None = None
    link_label: str | None = None
    attempts: int = 0
    problems: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    seconds: float = 0.0


def ask_about_page(db: Session, request: PageRequest) -> PageAnswer:
    model_input, refs = build_model_input(db, request)
    request_id = f"req_{uuid.uuid4().hex}"
    answer = PageAnswer(status="unavailable", model=config.ORION_INTERPRETER_MODEL)
    for attempt in range(1, MAX_ATTEMPTS + 1):
        started = time.monotonic()
        result = _call(model_input)
        seconds = time.monotonic() - started
        _count(answer, result, seconds)
        answer.attempts = attempt
        output = result.output
        if result.status != "completed" or not output:
            problem = result.error or f"the model gave no answer ({result.status})"
            answer.status = "unavailable"
            answer.problems.append(problem)
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome="unavailable", problem=problem, seconds=seconds)
            return answer
        kind = str(output.get("kind") or "")
        answer.summary = str(output.get("summary") or "")
        if kind in ("question", "design", "elsewhere"):
            answer.status = "question" if kind == "question" else "design" if kind == "design" else "elsewhere"
            answer.question = str(output.get("question") or "")
            screen = SCREENS.get(str(output.get("screen") or ""))
            if kind == "elsewhere" and screen is not None:
                answer.link, answer.link_label = screen[0], f"Open {screen[1]}"
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome=kind, problem="", seconds=seconds)
            return answer
        try:
            answer.sections, answer.changes = apply_answer(output, refs)
        except Refused as exc:
            answer.status = "refused"
            answer.problems.append(str(exc))
            log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                        outcome="refused", problem=str(exc), seconds=seconds)
            model_input = {**model_input, "previous_attempt": {"answer": output, "refused_because": str(exc)}}
            continue
        answer.status = "change"
        log_attempt(request_id=request_id, attempt=attempt, model_input=model_input, result=result,
                    outcome="change", problem="", seconds=seconds)
        return answer
    return answer


def _call(model_input: dict[str, Any]) -> OrionModelResult:
    return run_orion_json_model(
        model_input=model_input,
        response_name="orion_page_change",
        json_schema=RESPONSE_SCHEMA,
        system_prompt=SYSTEM_PROMPT,
        model=config.ORION_INTERPRETER_MODEL,
        max_output_tokens=config.ORION_INTERPRETER_MAX_OUTPUT_TOKENS,
        timeout_seconds=config.ORION_INTERPRETER_TIMEOUT_SECONDS,
    )


def _count(answer: PageAnswer, result: OrionModelResult, seconds: float) -> None:
    usage = result.usage
    details = usage.get("input_tokens_details")
    answer.input_tokens += int(usage.get("input_tokens") or 0)
    answer.output_tokens += int(usage.get("output_tokens") or 0)
    answer.cached_tokens += int(details.get("cached_tokens") or 0) if isinstance(details, dict) else 0
    answer.seconds += seconds
