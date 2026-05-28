from __future__ import annotations

from typing import Any


EXPECTED_TEMPLATE_KEYS = {
    "value",
    "label",
    "description",
    "structured_fields",
}

EXPECTED_FIELD_KEYS = {
    "name",
    "label",
    "input",
    "description",
    "default",
    "placeholder",
    "rows",
    "options",
    "ui",
}

EXPECTED_OPTION_KEYS = {
    "value",
    "label",
    "ui",
}

ALLOWED_FIELD_INPUTS = {"text", "textarea", "email", "select"}


def assert_page_template_contract(template: dict[str, Any]) -> None:
    missing = EXPECTED_TEMPLATE_KEYS - set(template.keys())
    assert not missing, f"Missing template keys: {missing}"

    for key in template:
        assert key == key.lower(), f"Template key should be snake_case/lowercase: {key}"

    assert isinstance(template["value"], str)
    assert template["value"], "template.value must not be empty"
    assert isinstance(template["label"], str)
    assert template["label"], "template.label must not be empty"
    assert template["description"] is None or isinstance(template["description"], str)
    assert isinstance(template["structured_fields"], list)

    for field in template["structured_fields"]:
        assert_page_template_field_contract(field)


def assert_page_template_field_contract(field: dict[str, Any]) -> None:
    assert isinstance(field, dict), "structured_fields entries must be objects"

    missing = EXPECTED_FIELD_KEYS - set(field.keys())
    assert not missing, f"Missing structured field keys: {missing}"

    assert isinstance(field["name"], str)
    assert field["name"], "structured field name must not be empty"
    assert isinstance(field["label"], str)
    assert field["label"], "structured field label must not be empty"
    assert field["input"] in ALLOWED_FIELD_INPUTS
    assert field["description"] is None or isinstance(field["description"], str)
    assert field["default"] is None or isinstance(field["default"], str)
    assert field["placeholder"] is None or isinstance(field["placeholder"], str)
    assert field["rows"] is None or isinstance(field["rows"], int)
    assert isinstance(field["options"], list)
    assert field["ui"] is None or isinstance(field["ui"], str)

    for option in field["options"]:
        assert_page_template_option_contract(option)


def assert_page_template_option_contract(option: dict[str, Any]) -> None:
    assert isinstance(option, dict), "field options must be objects"

    missing = EXPECTED_OPTION_KEYS - set(option.keys())
    assert not missing, f"Missing field option keys: {missing}"

    assert isinstance(option["value"], str)
    assert isinstance(option["label"], str)
    assert option["ui"] is None or isinstance(option["ui"], str)


def assert_page_template_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "template response data must be an object"
    assert "template" in data, "template response data must contain template"

    template = data["template"]
    assert isinstance(template, dict), "data.template must be an object"
    assert_page_template_contract(template)
    return template
