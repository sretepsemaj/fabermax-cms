from __future__ import annotations

from pathlib import Path

from app.core.config import DATA_DIR


def default_export_repo_root(run_id: str) -> Path:
    return DATA_DIR / "exports" / run_id / "repo"
