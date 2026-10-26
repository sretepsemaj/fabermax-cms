from __future__ import annotations

from typing import Any

SITE_PROFILE_KEYS = {
    "id",
    "profile_key",
    "profile_version",
    "label",
    "description",
    "status",
    "is_active",
    "media_vocabulary",
    "localization",
    "template_defaults",
    "setup_questions",
    "agent_notes",
    "metadata",
    "created_at",
    "updated_at",
}
SITE_PROFILE_STR_KEYS = {
    "profile_key",
    "profile_version",
    "label",
    "description",
    "status",
    "agent_notes",
    "created_at",
    "updated_at",
}
MEDIA_VOCABULARY_KEYS = {"roles", "collections"}
LOCALIZATION_KEYS = {"admin_locale", "fallback_locale", "enabled_locales"}
SETUP_QUESTION_KEYS = {"key", "question", "examples"}


def assert_site_profile_contract(site_profile: Any) -> None:
    """A site profile object as returned by the admin, public and i18n language endpoints."""
    assert isinstance(site_profile, dict), "site profile must be an object"
    assert set(site_profile.keys()) == SITE_PROFILE_KEYS, (
        f"site profile keys mismatch: missing {SITE_PROFILE_KEYS - set(site_profile)}, "
        f"extra {set(site_profile) - SITE_PROFILE_KEYS}"
    )

    assert isinstance(site_profile["id"], int)
    assert isinstance(site_profile["is_active"], bool)
    for key in SITE_PROFILE_STR_KEYS:
        assert isinstance(site_profile[key], str), f"{key} must be a string"
    assert isinstance(site_profile["template_defaults"], dict)
    assert isinstance(site_profile["metadata"], dict)

    media_vocabulary = site_profile["media_vocabulary"]
    assert isinstance(media_vocabulary, dict), "media_vocabulary must be an object"
    assert set(media_vocabulary.keys()) == MEDIA_VOCABULARY_KEYS
    for key in MEDIA_VOCABULARY_KEYS:
        _assert_str_list(media_vocabulary[key], f"media_vocabulary.{key}")

    localization = site_profile["localization"]
    assert isinstance(localization, dict), "localization must be an object"
    assert set(localization.keys()) == LOCALIZATION_KEYS
    assert isinstance(localization["admin_locale"], str)
    assert isinstance(localization["fallback_locale"], str)
    _assert_str_list(localization["enabled_locales"], "localization.enabled_locales")

    assert isinstance(site_profile["setup_questions"], list)
    for question in site_profile["setup_questions"]:
        assert isinstance(question, dict), "setup question must be an object"
        assert set(question.keys()) == SETUP_QUESTION_KEYS
        assert isinstance(question["key"], str)
        assert isinstance(question["question"], str)
        _assert_str_list(question["examples"], "setup_questions[].examples")


def _assert_str_list(value: Any, label: str) -> None:
    assert isinstance(value, list), f"{label} must be a list"
    for item in value:
        assert isinstance(item, str), f"{label} items must be strings"
