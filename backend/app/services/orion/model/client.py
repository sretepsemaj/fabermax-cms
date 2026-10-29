from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from typing import Any

from pydantic import BaseModel, Field

from app.core import config

logger = logging.getLogger(__name__)
OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"


class OrionModelResult(BaseModel):
    provider: str
    model: str
    status: str
    output: dict[str, Any] | None = None
    raw_text: str = ""
    usage: dict[str, Any] = Field(default_factory=dict)
    error: str = ""


def _safe_disabled_result(status: str, error: str = "", *, model: str | None = None) -> OrionModelResult:
    return OrionModelResult(
        provider=config.ORION_MODEL_PROVIDER,
        model=model or config.ORION_MODEL_NAME,
        status=status,
        error=error,
    )


def _response_text(body: dict[str, Any]) -> str:
    output_text = body.get("output_text")
    if isinstance(output_text, str):
        return output_text.strip()

    chunks: list[str] = []
    output = body.get("output")
    if isinstance(output, list):
        for item in output:
            if not isinstance(item, dict):
                continue
            content = item.get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict):
                    continue
                text = part.get("text")
                if isinstance(text, str):
                    chunks.append(text)
    return "\n".join(chunks).strip()


def _usage(body: dict[str, Any]) -> dict[str, Any]:
    usage = body.get("usage")
    return usage if isinstance(usage, dict) else {}


def _json_format(response_name: str, json_schema: dict[str, Any] | None) -> dict[str, Any]:
    if json_schema:
        return {
            "type": "json_schema",
            "name": response_name,
            "schema": json_schema,
            "strict": True,
        }
    return {"type": "json_object"}


def _openai_payload(
    *,
    model_input: dict[str, Any],
    response_name: str,
    json_schema: dict[str, Any] | None,
    system_prompt: str,
    model: str,
    max_output_tokens: int,
) -> dict[str, Any]:
    return {
        "model": model,
        "input": [
            {
                "role": "system",
                "content": [
                    {
                        "type": "input_text",
                        "text": system_prompt,
                    }
                ],
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": json.dumps(model_input, ensure_ascii=False, sort_keys=True),
                    }
                ],
            },
        ],
        "max_output_tokens": max_output_tokens,
        "text": {
            "format": _json_format(response_name, json_schema),
        },
    }


def _post_openai(payload: dict[str, Any], timeout: int) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        OPENAI_RESPONSES_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {config.OPENAI_API_KEY}",
            "Content-Type": "application/json",
        },
    )

    with urllib.request.urlopen(
        request,
        timeout=timeout,
    ) as response:
        raw = response.read().decode("utf-8")
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}


def run_orion_json_model(
    *,
    model_input: dict[str, Any],
    response_name: str = "orion_response",
    json_schema: dict[str, Any] | None = None,
    system_prompt: str = (
        "You are Mini Orion, a careful CMS setup assistant. Return JSON only. "
        "Never translate JSON keys or enum values. Use the provided context "
        "and response shapes exactly."
    ),
    model: str | None = None,
    max_output_tokens: int | None = None,
    timeout_seconds: int | None = None,
) -> OrionModelResult:
    """Call the model; `model` and the limits default to Orion's small model, for agents that need more."""
    model_name = model or config.ORION_MODEL_NAME
    if not config.ORION_MODEL_ENABLED:
        return _safe_disabled_result("disabled", model=model_name)

    if config.ORION_MODEL_PROVIDER != "openai":
        return _safe_disabled_result(
            "unsupported_provider",
            f"Unsupported Orion model provider: {config.ORION_MODEL_PROVIDER}",
            model=model_name,
        )

    if not config.OPENAI_API_KEY:
        return _safe_disabled_result("missing_key", "OPENAI_API_KEY is not configured", model=model_name)

    payload = _openai_payload(
        model_input=model_input,
        response_name=response_name,
        json_schema=json_schema,
        system_prompt=system_prompt,
        model=model_name,
        max_output_tokens=max_output_tokens or config.ORION_MODEL_MAX_OUTPUT_TOKENS,
    )

    try:
        body = _post_openai(payload, timeout_seconds or config.ORION_MODEL_TIMEOUT_SECONDS)
        raw_text = _response_text(body)
        output = json.loads(raw_text) if raw_text else None
        if output is not None and not isinstance(output, dict):
            return OrionModelResult(
                provider=config.ORION_MODEL_PROVIDER,
                model=model_name,
                status="invalid_json_shape",
                raw_text=raw_text,
                usage=_usage(body),
                error="Model returned JSON, but not a JSON object",
            )

        return OrionModelResult(
            provider=config.ORION_MODEL_PROVIDER,
            model=model_name,
            status="completed",
            output=output,
            raw_text=raw_text,
            usage=_usage(body),
        )
    except json.JSONDecodeError as exc:
        return OrionModelResult(
            provider=config.ORION_MODEL_PROVIDER,
            model=model_name,
            status="invalid_json",
            usage={},
            error=str(exc),
        )
    except urllib.error.HTTPError as exc:
        return OrionModelResult(
            provider=config.ORION_MODEL_PROVIDER,
            model=model_name,
            status="http_error",
            usage={},
            error=f"OpenAI request failed with HTTP {exc.code}",
        )
    except Exception as exc:
        logger.exception("Orion model request failed")
        return OrionModelResult(
            provider=config.ORION_MODEL_PROVIDER,
            model=model_name,
            status="error",
            usage={},
            error=str(exc),
        )
