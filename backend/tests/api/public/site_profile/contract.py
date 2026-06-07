from __future__ import annotations

from typing import Any


EXPECTED_SITE_PROFILE_KEYS = {
    "id",
    "profile_key",
    "profile_version",
    "label",
    "description",
    "status",
    "is_active",
    "media_vocabulary",
    "localization",
    "enabled_templates",
    "default_pages",
    "template_defaults",
    "setup_questions",
    "agent_notes",
    "metadata",
    "created_at",
    "updated_at",
}


def assert_object(value: Any, label: str) -> dict[str, Any]:
    assert isinstance(value, dict), f"{label} must be an object"
    return value



def assert_string_list(value: Any, label: str) -> list[str]:
    assert isinstance(value, list), f"{label} must be a list"
    for item in value:
        assert isinstance(item, str), f"{label} items must be strings"
    return value



def assert_site_profile_contract(site_profile: dict[str, Any]) -> None:
    missing = EXPECTED_SITE_PROFILE_KEYS - set(site_profile.keys())
    assert not missing, f"Missing site profile keys: {missing}"

    assert isinstance(site_profile["id"], int)
    assert isinstance(site_profile["profile_key"], str)
    assert isinstance(site_profile["profile_version"], str)
    assert isinstance(site_profile["label"], str)
    assert isinstance(site_profile["description"], str)
    assert isinstance(site_profile["status"], str)
    assert isinstance(site_profile["is_active"], bool)
    assert isinstance(site_profile["created_at"], str)
    assert isinstance(site_profile["updated_at"], str)
    assert isinstance(site_profile["enabled_templates"], list)
    assert isinstance(site_profile["template_defaults"], dict)
    assert isinstance(site_profile["setup_questions"], list)
    assert isinstance(site_profile["agent_notes"], str)
    assert isinstance(site_profile["metadata"], dict)

    media_vocabulary = assert_object(site_profile["media_vocabulary"], "media_vocabulary")
    assert_string_list(media_vocabulary.get("roles"), "media_vocabulary.roles")
    assert_string_list(media_vocabulary.get("collections"), "media_vocabulary.collections")

    localization = assert_object(site_profile["localization"], "localization")
    assert isinstance(localization.get("admin_locale"), str)
    assert isinstance(localization.get("fallback_locale"), str)
    assert_string_list(localization.get("enabled_locales"), "localization.enabled_locales")

    default_pages = site_profile["default_pages"]
    assert isinstance(default_pages, list), "default_pages must be a list"
    for page in default_pages:
        page_obj = assert_object(page, "default_pages[]")
        assert isinstance(page_obj.get("title"), str)
        assert isinstance(page_obj.get("path"), str)
        assert isinstance(page_obj.get("template"), str)

    setup_questions = site_profile["setup_questions"]
    assert isinstance(setup_questions, list), "setup_questions must be a list"
    for question in setup_questions:
        question_obj = assert_object(question, "setup_questions[]")
        assert isinstance(question_obj.get("key"), str)
        assert isinstance(question_obj.get("question"), str)
        assert_string_list(question_obj.get("examples"), "setup_questions[].examples")
