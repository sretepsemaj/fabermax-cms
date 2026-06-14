from __future__ import annotations

from typing import Any


EXPECTED_DECISION_KEYS = {
    "answer",
    "card_key",
    "confidence",
    "domain_key",
    "message",
    "mode",
    "offer_navigation",
    "proposal_task",
    "reason",
    "request_id",
    "should_change_draft",
    "target_card_key",
    "target_domain_key",
    "topic",
    "model_status",
}

ALLOWED_DECISION_MODES = {
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
    "off_topic",
}

EXPECTED_PROPOSAL_TASKS = {
    "site_config_branding_summary",
    "site_config_typography_summary",
    "site_config_theme_summary",
    "site_config_components_summary",
    "site_config_seo_summary",
}


def assert_orion_site_config_decide_contract(data: dict[str, Any]) -> dict[str, Any]:
    missing = EXPECTED_DECISION_KEYS - set(data.keys())
    assert not missing, f"Missing decision keys: {missing}"

    assert isinstance(data["mode"], str)
    assert data["mode"] in ALLOWED_DECISION_MODES
    assert data["domain_key"] == "site_config"
    assert isinstance(data["message"], str)
    assert isinstance(data["proposal_task"], str)
    assert data["proposal_task"] in EXPECTED_PROPOSAL_TASKS

    request_id = data["request_id"]
    assert request_id is None or isinstance(request_id, str)

    answer = data["answer"]
    assert answer is None or isinstance(answer, str)

    card_key = data["card_key"]
    assert card_key is None or isinstance(card_key, str)

    assert isinstance(data["confidence"], str)
    assert data["confidence"] in {"low", "medium", "high"}

    model_input = data.get("model_input")
    assert model_input is None or isinstance(model_input, dict)

    for key in ("reason", "topic", "target_card_key", "target_domain_key", "model_status"):
        value = data[key]
        assert value is None or isinstance(value, str), f"{key} must be a string or null"

    assert isinstance(data["offer_navigation"], bool)
    assert isinstance(data["should_change_draft"], bool)
    return data
