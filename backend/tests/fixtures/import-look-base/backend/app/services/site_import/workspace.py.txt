"""Where an import keeps what it read: one folder per site and run.

    imports/sites/<site public id>/<run id>/
        raw/        every page exactly as the old site sent it
        plan.json   what the reader found, the input to the preview and apply
        outline.json  Orion's plan for the pages, when it was asked (--orion)

The raw copies let an import be read again without asking the old site, and
show what a builder sends when the reader needs to learn something new.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from app.core.config import DATA_DIR
from app.schemas.site_import import ImportPlan
from app.utils.time import utc_now

IMPORT_ROOT = DATA_DIR / "imports"
PLAN_FILE = "plan.json"
OUTLINE_FILE = "outline.json"


def make_import_run_id() -> str:
    return f"import-{utc_now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"


def import_workspace(site_public_id: str, run_id: str) -> Path:
    return IMPORT_ROOT / "sites" / site_public_id / run_id


def save_plan(workspace: Path, plan: ImportPlan) -> Path:
    path = workspace / PLAN_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(plan.model_dump_json(indent=2), encoding="utf-8")
    return path


def load_plan(workspace: Path) -> ImportPlan:
    return ImportPlan.model_validate_json((workspace / PLAN_FILE).read_text(encoding="utf-8"))


def save_outline(workspace: Path, outline: dict[str, Any]) -> Path:
    path = workspace / OUTLINE_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(outline, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def latest_run_with(site_public_id: str, name: str) -> Path | None:
    """The site's newest run folder that has this file; run ids sort by time."""
    runs = sorted((IMPORT_ROOT / "sites" / site_public_id).glob(f"*/{name}"))
    return runs[-1].parent if runs else None
