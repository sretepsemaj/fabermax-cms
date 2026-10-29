from __future__ import annotations

from unittest.mock import patch

from app.core import config
from app.services.orion.model import client
from app.services.orion.model.client import run_orion_json_model


def _run(**overrides: object):
    body = {"output_text": "{}", "usage": {}}
    with (
        patch.object(config, "ORION_MODEL_ENABLED", True),
        patch.object(config, "OPENAI_API_KEY", "test-key"),
        patch.object(client, "_post_openai", return_value=body) as post,
    ):
        result = run_orion_json_model(model_input={}, **overrides)  # type: ignore[arg-type]
    return result, post.call_args.args


def test_calls_use_the_small_model_by_default() -> None:
    result, (payload, timeout) = _run()
    assert payload["model"] == result.model == config.ORION_MODEL_NAME
    assert (payload["max_output_tokens"], timeout) == (config.ORION_MODEL_MAX_OUTPUT_TOKENS, config.ORION_MODEL_TIMEOUT_SECONDS)


def test_an_agent_can_ask_for_its_own_model_and_limits() -> None:
    result, (payload, timeout) = _run(model="gpt-strong", max_output_tokens=9000, timeout_seconds=90)
    assert (payload["model"], result.model, payload["max_output_tokens"], timeout) == ("gpt-strong", "gpt-strong", 9000, 90)
