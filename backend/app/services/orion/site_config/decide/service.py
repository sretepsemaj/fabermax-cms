from __future__ import annotations

from app.schemas.orion import OrionSiteDecision, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.text import string_value

from .contract import (
    SITE_CONFIG_DECISION_SCHEMA,
    SITE_CONFIG_DECISION_SYSTEM_PROMPT,
    VALID_CARD_KEYS,
    VALID_CONFIDENCE,
    VALID_DOMAIN_KEYS,
    VALID_MODES,
    proposal_task_for_card,
    safe_choice,
    safe_nullable_choice,
)
from .fallbacks import fallback_answer
from .logging import log_site_config_decide_event, log_site_config_decide_payload
from .payload import active_card_key, build_site_config_decision_model_input


"""Run the Site Config router.

Build the broad decide payload, call the model, normalize the result, apply
fallback routing, and emit a compact handoff contract for downstream steps.
"""


def decide_site_config_route(
    message: str,
    current_draft: OrionSiteSummary | None = None,
    *,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    saved_card_values: dict[str, object] | None = None,
    request_id: str | None = None,
    workflow_id: str | None = None,
) -> OrionSiteDecision:
    admin_message = str(message or "").strip()
    model_input = build_site_config_decision_model_input(
        admin_message=admin_message,
        current_draft=current_draft,
        card_key=card_key,
        current_card_draft=current_card_draft,
        saved_card_values=saved_card_values,
    )
    log_site_config_decide_payload(
        message=admin_message,
        card_key=card_key,
        current_card_draft=current_card_draft,
        saved_card_values=saved_card_values,
        model_input=model_input,
        request_id=request_id,
        workflow_id=workflow_id,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_decision",
        json_schema=SITE_CONFIG_DECISION_SCHEMA,
        system_prompt=SITE_CONFIG_DECISION_SYSTEM_PROMPT,
    )
    resolved_active_card_key = active_card_key(model_input)

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        mode = safe_choice(string_value(output.get("mode")), VALID_MODES, "off_topic")
        confidence = safe_choice(string_value(output.get("confidence")), VALID_CONFIDENCE, "low")
        topic = string_value(output.get("topic")) or None
        target_card_key = safe_nullable_choice(string_value(output.get("target_card_key")) or None, VALID_CARD_KEYS)
        target_domain_key = safe_nullable_choice(
            string_value(output.get("target_domain_key")) or None,
            VALID_DOMAIN_KEYS,
        )
        answer = string_value(output.get("answer")) or None

        topic, target_card_key, target_domain_key, answer = fallback_answer(
            admin_message,
            active_card_key=resolved_active_card_key,
            mode=mode,
            topic=topic,
            target_card_key=target_card_key,
            target_domain_key=target_domain_key,
            answer=answer,
        )

        if mode == "switch_card" and not target_card_key:
            mode = "answer_question" if answer else "off_topic"
        if mode == "redirect_domain" and not target_domain_key:
            mode = "answer_question" if answer else "off_topic"

        should_change_draft = bool(output.get("should_change_draft")) and mode == "update_card"
        offer_navigation = bool(output.get("offer_navigation")) and mode in {"switch_card", "redirect_domain"}
        resolved_card_key = safe_nullable_choice(
            string_value(output.get("card_key")) or resolved_active_card_key,
            VALID_CARD_KEYS,
        ) or resolved_active_card_key

        decision = OrionSiteDecision(
            mode=mode,  # type: ignore[arg-type]
            domain_key="site_config",
            card_key=resolved_card_key,
            target_card_key=target_card_key,
            target_domain_key=target_domain_key,
            offer_navigation=offer_navigation,
            topic=topic,
            answer=answer,
            message=admin_message,
            proposal_task=proposal_task_for_card(resolved_card_key),
            reason=string_value(output.get("reason")) or None,
            should_change_draft=should_change_draft,
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input=None,
            request_id=request_id,
            workflow_id=workflow_id,
        )
        log_site_config_decide_event(
            message=admin_message,
            card_key=card_key,
            current_card_draft=current_card_draft,
            saved_card_values=saved_card_values,
            model_input=model_input,
            model_result=model_result,
            decision=decision,
            request_id=request_id,
            workflow_id=workflow_id,
        )
        return decision

    topic, target_card_key, target_domain_key, answer = fallback_answer(
        admin_message,
        active_card_key=resolved_active_card_key,
        mode="answer_question",
        topic=None,
        target_card_key=None,
        target_domain_key=None,
        answer=None,
    )

    decision = OrionSiteDecision(
        mode="answer_question" if answer else "off_topic",
        domain_key="site_config",
        card_key=resolved_active_card_key,
        target_card_key=target_card_key,
        target_domain_key=target_domain_key,
        offer_navigation=bool(target_card_key or target_domain_key),
        topic=topic,
        answer=answer,
        message=admin_message,
        proposal_task=proposal_task_for_card(resolved_active_card_key),
        reason="fallback_without_model_output",
        should_change_draft=False,
        confidence="low",
        model_status=model_result.status,
        model_input=None,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    log_site_config_decide_event(
        message=admin_message,
        card_key=card_key,
        current_card_draft=current_card_draft,
        saved_card_values=saved_card_values,
        model_input=model_input,
        model_result=model_result,
        decision=decision,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    return decision
