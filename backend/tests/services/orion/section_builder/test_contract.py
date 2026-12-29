from __future__ import annotations

from pathlib import Path

from app.services.orion.section_builder.contract import TOKENS

FRONTEND = Path(__file__).resolve().parents[5] / "frontend/src"


def test_the_shared_theme_tokens_are_set_by_the_frontend() -> None:
    sources = "\n".join(path.read_text(encoding="utf-8") for path in FRONTEND.rglob("*") if path.suffix in {".ts", ".astro", ".css"})
    # Visitor motion styles no longer implement the builder's historical motion vocabulary.
    names = [token for group, tokens in TOKENS.items() if group != "motion" for token in tokens]
    # Scale steps are written as `--site-text-${name}`; the rest appear whole.
    missing = [name for name in names if name not in sources and not name.startswith(("--site-text-", "--site-space-"))]
    assert missing == []
