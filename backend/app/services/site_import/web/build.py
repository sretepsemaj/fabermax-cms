"""Local source-based preview. No CMS account, export run or publication."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image, ImageOps

from app.services.export.builder import build_static_astro_export
from app.services.site_import.web.mapping import build_snapshot
from app.services.site_import.web.proposal import Proposal
from app.services.site_import.web.review import check_build, write_review


def build_preview(capture_dir: Path, output: Path, proposal: Proposal, *, port: int = 8787) -> Path:
    if not 1024 <= port <= 65535:
        raise ValueError("Choose a local port between 1024 and 65535")
    if output.exists() and any(output.iterdir()):
        raise ValueError("Preview output must be empty; no existing work is overwritten")
    output.mkdir(parents=True, exist_ok=True, mode=0o700)
    capture = json.loads((capture_dir / "capture.json").read_text())
    images = json.loads((capture_dir / "images.json").read_text())
    snapshot, report = build_snapshot(capture, images, proposal)
    snapshot_dir = output / "snapshot"
    snapshot_dir.mkdir()
    for key, data in snapshot.items():
        (snapshot_dir / f"{key}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    public = output / "public"
    shutil.copytree(capture_dir / "public", public)
    share_dir = public / "demo-assets"
    share_dir.mkdir(exist_ok=True)
    home_edit = proposal.pages.get("/")
    hero_url = home_edit.hero_image if home_edit else None
    hero = images.get(hero_url, {}) if hero_url else next((v for v in images.values() if v.get("status") == "local"), {})
    if not hero.get("path"):
        raise ValueError("A local source image is required for the preview sharing image")
    image_path = (public / hero["path"].lstrip("/")).resolve()
    if not image_path.is_relative_to(public.resolve()):
        raise ValueError("Image path escapes the private preview")
    with Image.open(image_path) as image:
        ImageOps.fit(image.convert("RGB"), (1200, 630)).save(share_dir / "share.png")
    (public / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    origin = f"http://127.0.0.1:{port}"
    (snapshot_dir / 'manifest.json').write_text(json.dumps({'settings': {'base_path': '/', 'public_site_url': origin}}))
    dist = output / "dist"
    build_static_astro_export(snapshot_dir=snapshot_dir, public_dir=public, dist_dir=dist,
                             workspace=output, public_site_url=origin, local_demo=True, preview_kind="migration")
    write_review(dist, report)
    checks = check_build(dist, snapshot, origin)
    (output / "migration-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    (output / "checks.json").write_text(json.dumps(checks, indent=2))
    (output / "proposal.json").write_text(proposal.model_dump_json(indent=2))
    if not checks["passed"]:
        raise ValueError("Private preview checks failed; see checks.json")
    return dist
