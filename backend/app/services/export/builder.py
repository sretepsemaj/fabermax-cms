from __future__ import annotations

import logging
import os
import shutil
import subprocess
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from sqlalchemy.orm import Session

from app.core.config import MEDIA_DIR
from app.schemas.export import (
    ExportBuildSettings,
    ExportIssue,
    ExportRun,
    ExportSettings,
)
from app.services.export.manifest import (
    create_export_run,
    export_workspace_path,
    make_export_run_id,
)
from app.services.export.media import copy_media_urls, iter_media_urls
from app.services.export.picture_first import (
    PictureFirstExportFailure,
    check_picture_first,
    issues_from_build_output,
    picture_first_snapshot,
)
from app.services.export.preflight import analyze_export_state
from app.services.export.repo import shape_static_export_repo
from app.services.export.snapshot import (
    build_export_snapshot_db,
    write_export_snapshot_files,
)

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[4]
FRONTEND_ROOT = REPO_ROOT / "frontend"


def create_static_build_placeholder_db(
    db: Session,
    *,
    settings: ExportSettings | None = None,
) -> ExportRun:
    export_settings = ExportBuildSettings.model_validate((settings or ExportSettings()).model_dump())
    snapshot = build_export_snapshot_db(db)
    preflight = analyze_export_state(
        pages=list(snapshot.get("pages") or []),
        media=list(snapshot.get("media") or []),
        media_root=MEDIA_DIR,
        extra_data={
            "site_profile": snapshot.get("site_profile") or {},
            "site_config": snapshot.get("site_config") or {},
            "header_nav": snapshot.get("header_nav") or {},
            "footer": snapshot.get("footer") or {},
        },
    )
    if not preflight.ready:
        return create_export_run(
            db,
            status="preflight_failed",
            stage="preflight",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=preflight.errors,
        )

    run_id = make_export_run_id()
    workspace = export_workspace_path(db, run_id)
    snapshot_dir = workspace / "snapshot"
    work_public_root = workspace / "work" / "public"
    dist_dir = workspace / "dist"

    try:
        write_export_snapshot_files(
            snapshot=snapshot,
            snapshot_dir=snapshot_dir,
            run_id=run_id,
            settings=export_settings,
            preflight=preflight,
        )
        copy_errors = copy_media_urls(
            iter_media_urls(snapshot),
            public_root=work_public_root,
            media_root=MEDIA_DIR,
        )
    except Exception as exc:
        logger.exception("Export snapshot/media preparation failed")
        return create_export_run(
            db,
            run_id=run_id,
            status="failed",
            stage="snapshot_media_copy",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=[
                ExportIssue(
                    code="EXPORT_ARTIFACT_WRITE_FAILED",
                    severity="error",
                    message="Export snapshot or media workspace could not be written.",
                    details={"error": str(exc)},
                )
            ],
            output_path=str(workspace),
        )

    if copy_errors:
        return create_export_run(
            db,
            run_id=run_id,
            status="failed",
            stage="media_copy",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=copy_errors,
            output_path=str(workspace),
        )

    try:
        build_static_astro_export(
            snapshot_dir=snapshot_dir,
            public_dir=work_public_root,
            dist_dir=dist_dir,
            workspace=workspace,
            base_path=export_settings.base_path,
            public_site_url=export_settings.public_site_url,
        )
    except Exception as exc:
        logger.exception("Static export build failed")
        _remove_deliverables(workspace, dist_dir)
        return create_export_run(
            db,
            run_id=run_id,
            status="failed",
            stage="static_export_build",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=exc.issues if isinstance(exc, PictureFirstExportFailure) else [
                ExportIssue(
                    code="EXPORT_STATIC_BUILD_FAILED",
                    severity="error",
                    message="Static Astro export build failed.",
                    details={"error": str(exc), "dist_path": str(dist_dir)},
                )
            ],
            output_path=str(workspace),
        )

    try:
        repo_dir = shape_static_export_repo(workspace=workspace, run_id=run_id)
    except Exception as exc:
        logger.exception("Export repository shaping failed")
        _remove_deliverables(workspace, dist_dir)
        return create_export_run(
            db,
            run_id=run_id,
            status="failed",
            stage="repo_shape",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=[
                ExportIssue(
                    code="EXPORT_REPO_SHAPE_FAILED",
                    severity="error",
                    message="Static export could not be shaped into a publish-ready repo root.",
                    details={"error": str(exc), "repo_path": str(workspace / "repo")},
                )
            ],
            output_path=str(workspace),
        )

    return create_export_run(
        db,
        run_id=run_id,
        status="repo_shaped",
        stage="github_publish_not_implemented",
        settings=export_settings,
        warnings=[
            *preflight.warnings,
            ExportIssue(
                code="EXPORT_GITHUB_PUBLISH_NOT_IMPLEMENTED",
                severity="warning",
                message="Publish-ready repo root was shaped. GitHub customer repo sync is not implemented yet.",
                details={
                    "snapshot_path": str(snapshot_dir),
                    "media_public_path": str(work_public_root / "media"),
                    "dist_path": str(dist_dir),
                    "repo_path": str(repo_dir),
                },
            ),
        ],
        errors=[],
        output_path=str(workspace),
    )


def build_static_astro_export(
    *,
    snapshot_dir: Path,
    public_dir: Path,
    dist_dir: Path,
    workspace: Path,
    public_site_url: str,
    base_path: str = "/",
    local_demo: bool = False,
    preview_kind: Literal["fictional", "migration"] = "fictional",
) -> None:
    destination = ExportBuildSettings(public_site_url=public_site_url, base_path=base_path)
    if preview_kind not in {"fictional", "migration"}:
        raise ValueError("Unknown private preview kind")
    if local_demo and urlsplit(destination.public_site_url).hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("A local demonstration must use a loopback address")
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.parent.mkdir(parents=True, exist_ok=True)
    public_dir.mkdir(parents=True, exist_ok=True)
    export_src_dir: Path | None = None
    try:
        picture_first = not local_demo and picture_first_snapshot(snapshot_dir)
        if picture_first:
            # Default Look retains its original font-loading policy and needs no local assets.
            if picture_first_snapshot(snapshot_dir, own_look=True):
                shutil.copytree(FRONTEND_ROOT / "public" / "fonts", public_dir / "fonts", dirs_exist_ok=True)
            check_picture_first(frontend=FRONTEND_ROOT, snapshot_dir=snapshot_dir,
                                base_path=destination.base_path, public_site_url=destination.public_site_url)
        export_src_dir = prepare_static_export_src(workspace)
        if picture_first:
            (export_src_dir / "pages" / "404.astro").write_text(
                "---\nimport { exportNotFound } from '../features/export/pictureFirst';\n"
                "export const prerender = true;\nreturn exportNotFound();\n---\n", encoding="utf-8")
        _run_static_build(snapshot_dir=snapshot_dir, public_dir=public_dir, dist_dir=dist_dir,
                          export_src_dir=export_src_dir, destination=destination,
                          local_demo=local_demo, preview_kind=preview_kind)
    except BaseException:
        _remove_deliverables(workspace, dist_dir)
        raise
    finally:
        if export_src_dir is not None:
            shutil.rmtree(export_src_dir, ignore_errors=True)


def _remove_deliverables(workspace: Path, dist_dir: Path) -> None:
    for path in (dist_dir, workspace / "repo"):
        if path.exists():
            shutil.rmtree(path)


def _run_static_build(*, snapshot_dir: Path, public_dir: Path, dist_dir: Path,
                      export_src_dir: Path, destination: ExportBuildSettings,
                      local_demo: bool, preview_kind: str) -> None:
    env = {
        **os.environ,
        "CMS_EXPORT_SNAPSHOT_DIR": str(snapshot_dir),
        # Explicitly off for ordinary exports, even if inherited from the shell.
        "CMS_LOCAL_DEMO": "true" if local_demo else "false",
        "CMS_LOCAL_PREVIEW_KIND": preview_kind if local_demo else "fictional",
        "CMS_EXPORT_PUBLIC_DIR": str(public_dir),
        "CMS_EXPORT_OUT_DIR": str(dist_dir),
        "CMS_EXPORT_SRC_DIR": str(export_src_dir),
        "CMS_EXPORT_BASE_PATH": destination.base_path,
        "CMS_EXPORT_SITE_URL": destination.public_site_url,
        "ASTRO_CHECK_ORIGIN": "false",
    }
    result = subprocess.run(
        # Invoke Astro directly: on timeout subprocess.run kills the actual build,
        # not an npm parent that could leave a writer running after cleanup.
        ["node", str(_astro_cli()), "build"],
        cwd=FRONTEND_ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )
    if result.returncode != 0:
        output = "\n".join(part for part in [result.stdout, result.stderr] if part).strip()
        issues = issues_from_build_output(output)
        if issues:
            raise PictureFirstExportFailure(issues)
        raise RuntimeError(output[-4000:] or f"Astro build exited with {result.returncode}")


def _astro_cli() -> Path:
    for directory in (FRONTEND_ROOT, *FRONTEND_ROOT.parents):
        cli = directory / "node_modules" / "astro" / "astro.js"
        if cli.is_file():
            return cli
    raise RuntimeError("Installed Astro CLI was not found")


# How a page says it runs on the server, never in a static build.
SERVER_ONLY_MARKER = "export const prerender = false;"


def prepare_static_export_src(workspace: Path) -> Path:
    export_src_dir = FRONTEND_ROOT / ".astro" / "export-src" / workspace.name
    if export_src_dir.exists():
        shutil.rmtree(export_src_dir)
    try:
        shutil.copytree(FRONTEND_ROOT / "src", export_src_dir, ignore=_ignore_static_export_src)
        _patch_static_export_pages(export_src_dir)
        _drop_server_only_pages(export_src_dir)
        admin_pages = export_src_dir / "pages" / "admin"
        if admin_pages.exists():
            shutil.rmtree(admin_pages)
        return export_src_dir
    except BaseException:
        shutil.rmtree(export_src_dir, ignore_errors=True)
        raise


def _ignore_static_export_src(directory: str, names: list[str]) -> set[str]:
    if Path(directory) == FRONTEND_ROOT / "src" / "pages":
        return {"admin"} & set(names)
    return set()


def _drop_server_only_pages(export_src_dir: Path) -> None:
    """Leave out pages that only work on the CMS server, such as /login.

    A static build fails on any page still marked `prerender = false`, and an
    exported site has no server to run them on anyway.
    """
    for path in (export_src_dir / "pages").rglob("*"):
        if path.suffix in {".astro", ".ts", ".js"} and SERVER_ONLY_MARKER in path.read_text(encoding="utf-8"):
            path.unlink()


def _patch_static_export_pages(export_src_dir: Path) -> None:
    replacements = {
        export_src_dir / "pages" / "[...path].astro": (
            "import CmsPageRenderer from '../features/pages/public/components/CmsPageRenderer.astro';",
            (
                "import CmsPageRenderer from '../features/pages/public/components/CmsPageRenderer.astro';\n"
                "import { getExportPageStaticPaths } from '../features/export/routes';\n\n"
                "export const prerender = true;\n\n"
                "export function getStaticPaths() {\n\treturn getExportPageStaticPaths();\n}"
            )
        ),
        export_src_dir / "pages" / "[collection]" / "[category]" / "index.astro": (
            "export const prerender = false;",
            (
                "import { getExportMediaCategoryStaticPaths } from '../../../features/export/routes';\n\n"
                "export const prerender = true;\n\n"
                "export function getStaticPaths() {\n\treturn getExportMediaCategoryStaticPaths();\n}"
            )
        ),
        export_src_dir / "pages" / "[collection]" / "[category]" / "[slug].astro": (
            "export const prerender = false;",
            (
                "import { getExportMediaDetailStaticPaths } from '../../../features/export/routes';\n\n"
                "export const prerender = true;\n\n"
                "export function getStaticPaths() {\n\treturn getExportMediaDetailStaticPaths();\n}"
            )
        ),
    }
    for path, (old, new) in replacements.items():
        text = path.read_text(encoding="utf-8")
        if old not in text:
            raise RuntimeError(f"Could not patch static export page: {path}")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
