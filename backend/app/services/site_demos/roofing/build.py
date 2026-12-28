"""Build into an empty disposable directory. Never creates a database site."""
from __future__ import annotations

import json
from pathlib import Path

from app.services.export.builder import build_static_astro_export
from app.services.site_demos.roofing.assets import write_assets
from app.services.site_demos.roofing.review import review_demo
from app.services.site_demos.roofing.snapshot import write_snapshot


def build_demo(workspace: Path, *, port: int = 8787) -> Path:
    if not 1024 <= port <= 65535:
        raise ValueError("Use a local port between 1024 and 65535")
    workspace = workspace.resolve()
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError("The demo output directory must be empty; existing work is never replaced")
    workspace.mkdir(parents=True, exist_ok=True)
    snapshot = workspace / "snapshot"
    public = workspace / "public"
    dist = workspace / "dist"
    origin = f"http://127.0.0.1:{port}"
    write_snapshot(snapshot)
    (snapshot / 'manifest.json').write_text(json.dumps({'settings': {'base_path': '/', 'public_site_url': origin}}))
    write_assets(public)
    (public / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    build_static_astro_export(
        snapshot_dir=snapshot, public_dir=public, dist_dir=dist, workspace=workspace,
        public_site_url=origin, local_demo=True,
    )
    report = review_demo(dist, origin)
    (workspace / "review.json").write_text(json.dumps(report, indent=2))
    (workspace / "README.txt").write_text(
        "Local FaberMax design demonstration. Fictional business; no live enquiries.\n"
        "No customer data or external source-site content was used.\n"
        "Do not deploy this folder. noindex is not authentication.\n"
        "Serve only on loopback using build_roofing_demo.py --serve-existing.\n"
        "This entire output directory is disposable. The source fixtures and reusable designs remain in the repository.\n"
    )
    if report["errors"]:
        raise ValueError("Rendered demo review failed: " + "; ".join(report["errors"]))
    return dist
