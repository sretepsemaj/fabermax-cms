from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from pathlib import Path

from pydantic import ValidationError

from app.core.config import DATA_DIR
from app.schemas.export import ExportIssue, ExportRun, ExportRunStatus, ExportSettings

EXPORT_ROOT = DATA_DIR / "exports"
RUNS_PATH = EXPORT_ROOT / "runs.json"


class ExportHistoryError(RuntimeError):
    """Existing export history cannot safely be read or updated."""


def utc_now() -> datetime:
    return datetime.now(UTC)


def make_export_run_id() -> str:
    return f"export-{utc_now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"


def export_workspace_path(run_id: str) -> Path:
    return EXPORT_ROOT / run_id


def list_export_runs(limit: int = 20) -> list[ExportRun]:
    rows = _read_run_rows()
    runs = [ExportRun(**row) for row in rows]
    return sorted(runs, key=lambda run: run.created_at, reverse=True)[:limit]


def get_export_run(run_id: str) -> ExportRun | None:
    for run in list_export_runs(limit=200):
        if run.id == run_id:
            return run
    return None


def latest_export_run() -> ExportRun | None:
    runs = list_export_runs(limit=1)
    return runs[0] if runs else None


def create_export_run(
    *,
    status: ExportRunStatus,
    stage: str,
    settings: ExportSettings | None = None,
    warnings: list[ExportIssue] | None = None,
    errors: list[ExportIssue] | None = None,
    output_path: str | None = None,
    run_id: str | None = None,
) -> ExportRun:
    run = ExportRun(
        id=run_id or make_export_run_id(),
        created_at=utc_now(),
        status=status,
        stage=stage,
        settings=settings or ExportSettings(),
        warnings=warnings or [],
        errors=errors or [],
        output_path=output_path,
    )
    append_export_run(run)
    return run


def append_export_run(run: ExportRun) -> None:
    rows = _read_run_rows()
    rows.append(_model_to_json(run))
    _write_run_rows(rows[-100:])


def _read_run_rows() -> list[dict]:
    try:
        data = json.loads(RUNS_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ExportHistoryError("Export history could not be read; existing history was not changed.") from exc
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ExportHistoryError("Export history must contain a list of run records; existing history was not changed.")
    try:
        for row in data:
            ExportRun.model_validate(row)
    except ValidationError as exc:
        raise ExportHistoryError("Export history contains an invalid run record; existing history was not changed.") from exc
    return data


def _write_run_rows(rows: list[dict]) -> None:
    EXPORT_ROOT.mkdir(parents=True, exist_ok=True)
    RUNS_PATH.write_text(json.dumps(rows, indent=2, sort_keys=True), encoding="utf-8")


def _model_to_json(model: ExportRun) -> dict:
    if hasattr(model, "model_dump"):
        return model.model_dump(mode="json")
    return json.loads(model.json())
