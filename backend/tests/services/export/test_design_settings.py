"""DES_SET_1 / DES_SET_2 export uses the public identity contract."""
import json

from app.schemas.export import (
    ExportPreflightResult,
    ExportPreflightSummary,
    ExportSettings,
)
from app.services.export.snapshot import (
    build_export_snapshot_db,
    write_export_snapshot_files,
)
from app.services.site_config.commands import ensure_site_config_row


def test_DES_SET_1_DES_SET_2_snapshot(db, tmp_path):
    row = ensure_site_config_row(db)
    row.identity_json = {**row.identity_json, "page_design": "picture_first", "tagline": "Studio"}
    db.commit()
    snapshot = build_export_snapshot_db(db)
    identity = snapshot["site_config"]["identity"]
    assert identity["page_design"] == "picture_first"
    assert identity["tagline"] == "Studio"
    write_export_snapshot_files(
        snapshot=snapshot, snapshot_dir=tmp_path, run_id="test",
        settings=ExportSettings(),
        preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()),
    )
    assert json.loads((tmp_path / "site.json").read_text())["site_config"]["identity"] == identity
