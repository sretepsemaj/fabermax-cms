from __future__ import annotations

from typing import Any

from tests.api.public.site_profile.contract import assert_site_profile_contract


EXPECTED_CONTEXT_KEYS = {
    "allowed_media_roles",
    "allowed_templates",
    "goal",
    "proposal_shape",
    "required_summary_fields",
    "summary_shape",
    "task",
}

EXPECTED_DECISION_KEYS = {
    "answer",
    "card_key",
    "confidence",
    "mode",
    "offer_navigation",
    "reason",
    "should_change_draft",
    "target_card_key",
    "target_domain_key",
    "topic",
    "model_status",
}

EXPECTED_SUMMARY_KEYS = {
    "admin_message",
    "context",
    "model_status",
    "model_input",
    "suggested_profile_key",
    "site_type",
    "business_type",
    "primary_work",
    "audience",
    "tone",
    "suggested_templates",
    "suggested_default_pages",
    "suggested_media_roles",
    "suggested_collections",
    "deferred_to_site_config",
    "missing_fields",
}

EXPECTED_PROPOSAL_KEYS = {
    "profile_key",
    "profile_version",
    "label",
    "description",
    "status",
    "is_active",
    "media_vocabulary",
    "enabled_templates",
    "default_pages",
    "setup_questions",
    "agent_notes",
    "metadata",
}

ALLOWED_DECISION_MODES = {
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
    "off_topic",
}

EXPECTED_CARD_KEYS = ["site_type", "starter_pages", "media"]


def assert_object(value: Any, label: str) -> dict[str, Any]:
    assert isinstance(value, dict), f"{label} must be an object"
    return value



def assert_string_list(value: Any, label: str) -> list[str]:
    assert isinstance(value, list), f"{label} must be a list"
    for item in value:
        assert isinstance(item, str), f"{label} items must be strings"
    return value



def assert_orion_site_profile_context_contract(data: dict[str, Any]) -> None:
    missing = EXPECTED_CONTEXT_KEYS - set(data.keys())
    assert not missing, f"Missing context keys: {missing}"

    assert isinstance(data["task"], str)
    assert isinstance(data["goal"], str)

    allowed_templates = assert_string_list(data["allowed_templates"], "allowed_templates")
    assert allowed_templates, "allowed_templates must not be empty"

    allowed_media_roles = assert_string_list(data["allowed_media_roles"], "allowed_media_roles")
    assert allowed_media_roles, "allowed_media_roles must not be empty"

    required_summary_fields = assert_string_list(
        data["required_summary_fields"],
        "required_summary_fields",
    )
    assert "primary_work" in required_summary_fields

    summary_shape = assert_object(data["summary_shape"], "summary_shape")
    card_summary = assert_object(summary_shape.get("card_summary"), "summary_shape.card_summary")
    for card_key in EXPECTED_CARD_KEYS:
        assert card_key in card_summary, f"summary_shape.card_summary missing {card_key}"

    proposal_shape = assert_object(data["proposal_shape"], "proposal_shape")
    assert isinstance(proposal_shape.get("profile_key"), str)
    assert isinstance(proposal_shape.get("label"), str)
    assert isinstance(proposal_shape.get("description"), str)
    assert isinstance(proposal_shape.get("status"), str)



def assert_orion_site_profile_decide_contract(data: dict[str, Any]) -> dict[str, Any]:
    missing = EXPECTED_DECISION_KEYS - set(data.keys())
    assert not missing, f"Missing decision keys: {missing}"

    assert isinstance(data["mode"], str)
    assert data["mode"] in ALLOWED_DECISION_MODES, (
        f"Unexpected decision mode: {data['mode']}"
    )

    answer = data["answer"]
    assert answer is None or isinstance(answer, str), "answer must be a string or null"

    card_key = data["card_key"]
    assert card_key is None or isinstance(card_key, str), "card_key must be a string or null"

    assert isinstance(data["confidence"], str)
    assert data["confidence"] in {"low", "medium", "high"}

    model_input = data.get("model_input")
    assert model_input is None or isinstance(model_input, dict), "model_input must be an object when present"

    for key in ("reason", "topic", "target_card_key", "target_domain_key", "model_status"):
        value = data[key]
        assert value is None or isinstance(value, str), f"{key} must be a string or null"

    assert isinstance(data["offer_navigation"], bool)
    assert isinstance(data["should_change_draft"], bool)

    return data



def assert_orion_site_profile_summary_contract(summary: dict[str, Any]) -> None:
    missing = EXPECTED_SUMMARY_KEYS - set(summary.keys())
    assert not missing, f"Missing summary keys: {missing}"

    for key in (
        "admin_message",
        "suggested_profile_key",
        "site_type",
        "business_type",
        "primary_work",
        "audience",
        "model_status",
    ):
        assert isinstance(summary[key], str), f"summary.{key} must be a string"

    assert isinstance(summary["model_input"], dict)
    assert isinstance(summary["context"], dict) or summary["context"] is None
    assert_string_list(summary["tone"], "summary.tone")
    assert_string_list(summary["suggested_templates"], "summary.suggested_templates")
    assert_string_list(summary["suggested_default_pages"], "summary.suggested_default_pages")
    assert_string_list(summary["suggested_media_roles"], "summary.suggested_media_roles")
    assert_string_list(summary["suggested_collections"], "summary.suggested_collections")
    assert_string_list(summary["deferred_to_site_config"], "summary.deferred_to_site_config")
    assert_string_list(summary["missing_fields"], "summary.missing_fields")



def assert_orion_site_profile_proposal_contract(proposal: dict[str, Any]) -> None:
    missing = EXPECTED_PROPOSAL_KEYS - set(proposal.keys())
    assert not missing, f"Missing proposal keys: {missing}"

    assert isinstance(proposal["profile_key"], str)
    assert isinstance(proposal["profile_version"], str)
    assert isinstance(proposal["label"], str)
    assert isinstance(proposal["description"], str)
    assert isinstance(proposal["status"], str)
    assert isinstance(proposal["is_active"], bool)
    assert isinstance(proposal["enabled_templates"], list)
    assert isinstance(proposal["default_pages"], list)
    assert isinstance(proposal["setup_questions"], list)
    assert isinstance(proposal["agent_notes"], str)
    assert isinstance(proposal["metadata"], dict)

    media_vocabulary = assert_object(proposal["media_vocabulary"], "proposal.media_vocabulary")
    assert_string_list(media_vocabulary.get("roles"), "proposal.media_vocabulary.roles")
    assert_string_list(media_vocabulary.get("collections"), "proposal.media_vocabulary.collections")



def assert_orion_site_profile_apply_contract(site_profile: dict[str, Any]) -> None:
    assert_site_profile_contract(site_profile)
