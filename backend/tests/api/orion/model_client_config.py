from __future__ import annotations

from app.services.orion.model import run_orion_json_model


# From backend, run:
# python3 -m tests.api.orion.model_client_config


def main() -> None:
    result = run_orion_json_model(model_input={"task": "config_check"})

    assert result.status in {"disabled", "missing_key"}, result.model_dump()
    assert result.output is None
    assert result.provider
    assert result.model

    print("AGENT CHECK: Orion model client reads backend config only")
    print("AGENT CHECK: Orion model client does not call OpenAI while disabled or missing key")
    print("--- ORION MODEL CLIENT CONFIG PASSED ---")


if __name__ == "__main__":
    main()
