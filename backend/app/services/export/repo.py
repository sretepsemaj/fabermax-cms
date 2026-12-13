from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.config import DATA_DIR
from app.services.export.redirects import write_home_fallback, write_redirect_pages
from app.utils.slug import slugify


def default_export_repo_root(run_id: str) -> Path:
    return DATA_DIR / "exports" / run_id / "repo"


def shape_static_export_repo(*, workspace: Path, run_id: str) -> Path:
    dist_dir = workspace / "dist"
    repo_dir = workspace / "repo"
    if not dist_dir.is_dir():
        raise RuntimeError(f"Static export dist directory does not exist: {dist_dir}")

    if repo_dir.exists():
        shutil.rmtree(repo_dir)
    shutil.copytree(dist_dir, repo_dir, ignore=_ignore_dist_for_repo)

    (repo_dir / ".nojekyll").write_text("", encoding="utf-8")
    manifest = build_repo_manifest(workspace=workspace, run_id=run_id)
    # Old links: each old address sends visitors to its page now; anything else unknown goes home.
    base_path = manifest["publish_model"]["github_pages_base_path"]
    site = _read_json(workspace / "snapshot" / "site.json")
    listed = site.get("redirects")
    redirects = [item for item in listed if isinstance(item, dict)] if isinstance(listed, list) else []
    picture_first = site.get("site_config", {}).get("identity", {}).get("page_design") == "picture_first"
    not_found = (dist_dir / "404.html").read_bytes() if picture_first else None
    write_redirect_pages(repo_dir, redirects, base_path=base_path)
    if not_found is not None:
        # Explicit redirects must not replace the visitor export's Picture First 404.
        (repo_dir / "404.html").write_bytes(not_found)
    else:
        write_home_fallback(repo_dir, base_path=base_path)

    (repo_dir / "export-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    (repo_dir / "README.md").write_text(build_repo_readme(manifest), encoding="utf-8")
    return repo_dir


def _ignore_dist_for_repo(directory: str, names: list[str]) -> set[str]:
    if Path(directory).name == "dist":
        return {"export-src"} & set(names)
    return set()


def build_repo_manifest(*, workspace: Path, run_id: str) -> dict[str, Any]:
    snapshot_manifest = _read_json(workspace / "snapshot" / "manifest.json")
    site_snapshot = _read_json(workspace / "snapshot" / "site.json")
    # The site's name lives in site config; site profile describes the kind of site.
    site_config = site_snapshot.get("site_config") if isinstance(site_snapshot, dict) else {}
    identity = site_config.get("identity") if isinstance(site_config, dict) else {}
    site_name = _first_string(identity, ["site_name"]) or "site"
    site_slug = slugify(site_name, fallback="site")
    settings_data = snapshot_manifest.get("settings")
    settings = settings_data if isinstance(settings_data, dict) else {}
    base_path = settings.get("base_path") if isinstance(settings.get("base_path"), str) else "/"
    return {
        "run_id": run_id,
        "created_at": datetime.now(UTC).isoformat(),
        "phase": "repo_shaped",
        "source_phase": snapshot_manifest.get("phase"),
        "site": {
            "slug": site_slug,
            "name": site_name,
        },
        "paths": {
            "dist": "../dist",
            "snapshot": "../snapshot",
            "repo": ".",
        },
        "settings": settings,
        "publish_model": {
            "repo_scope": "one_persistent_repo_per_customer_website",
            "branch": "main",
            "github_pages_source": "root",
            "github_pages_base_path": base_path,
            "customer_repo_is_source_of_truth": False,
            "cms_database_is_source_of_truth": True,
            "replace_previous_generated_contents": True,
            "github_publish_implemented": False,
        },
        "contents": {
            "static_site_root": True,
            "cms_application_source_included": False,
            "github_pages_ready": True,
        },
    }


def build_repo_readme(manifest: dict[str, Any]) -> str:
    site = manifest.get("site") if isinstance(manifest, dict) else {}
    site_name = site.get("name") if isinstance(site, dict) else "Published site"
    run_id = manifest.get("run_id", "unknown")
    return f"""# {site_name}

This repository root contains generated static website files for GitHub Pages.

- Export run: `{run_id}`
- Publish source: root of `main`
- Editable source of truth: FaberMax CMS database / project backup
- Customer repo role: current published site target

Do not edit this repo expecting changes to flow back into the CMS. Future publishes replace these generated files from the CMS export pipeline.
"""


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _first_string(data: Any, keys: list[str]) -> str | None:
    if not isinstance(data, dict):
        return None
    for key in keys:
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None
