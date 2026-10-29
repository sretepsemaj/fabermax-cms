from __future__ import annotations

from pathlib import Path

from app.services.orion.section_builder.contract import COMPONENTS, TOKENS

FRONTEND = Path(__file__).resolve().parents[5] / "frontend/src"


def test_every_component_the_builder_is_told_about_exists() -> None:
    css = (FRONTEND / "styles/components.css").read_text(encoding="utf-8")
    assert [name for name in COMPONENTS if f".{name}" not in css] == []


def test_every_theme_variable_the_builder_is_told_about_is_set_by_the_frontend() -> None:
    sources = "\n".join(path.read_text(encoding="utf-8") for path in FRONTEND.rglob("*") if path.suffix in {".ts", ".astro", ".css"})
    names = [name for group in TOKENS.values() for name in group]
    # Scale steps are written as `--site-text-${name}`; the rest appear whole.
    missing = [name for name in names if name not in sources and not name.startswith(("--site-text-", "--site-space-"))]
    assert missing == []
