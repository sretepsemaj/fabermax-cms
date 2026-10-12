from __future__ import annotations

from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import MEDIA_DIR
from app.schemas.export import (
    ExportIssue,
    ExportPreflightResult,
    ExportPreflightSummary,
    MissingMediaFile,
)
from app.services.export.media import (
    existing_media_size,
    iter_media_urls,
    media_url_to_export_path,
)
from app.services.export.snapshot import build_export_snapshot_db
from app.services.export.types import (
    GITHUB_PAGES_WARNING_BYTES,
    RESERVED_EXACT_PATHS,
    RESERVED_PATH_PREFIXES,
    SUPPORTED_TEMPLATES,
)


def analyze_export_state(
    *,
    pages: list[dict[str, Any]],
    media: list[dict[str, Any]],
    media_root: Path = MEDIA_DIR,
    extra_data: Any = None,
) -> ExportPreflightResult:
    warnings: list[ExportIssue] = []
    errors: list[ExportIssue] = []
    missing_media: list[MissingMediaFile] = []
    media_urls: set[str] = set()
    unsupported_templates = 0
    route_issues = 0

    seen_paths: dict[str, int] = {}
    if not pages:
        errors.append(
            ExportIssue(
                code="EXPORT_NO_PUBLISHED_PAGES",
                severity="error",
                message="At least one published page is required before exporting a static site.",
            )
        )

    for page in pages:
        page_id = int(page.get("id") or 0)
        path = str(page.get("path") or "").strip() or "/"
        normalized_path = path if path.startswith("/") else f"/{path}"
        template = str(page.get("template") or "").strip().lower()

        seen_paths[normalized_path] = seen_paths.get(normalized_path, 0) + 1

        if template not in SUPPORTED_TEMPLATES:
            unsupported_templates += 1
            errors.append(
                ExportIssue(
                    code="EXPORT_UNSUPPORTED_TEMPLATE",
                    severity="error",
                    message=f"Published page uses unsupported template '{template or 'unknown'}'.",
                    location=f"page:{page_id}",
                    details={"path": normalized_path, "template": template},
                )
            )

        if normalized_path in RESERVED_EXACT_PATHS or normalized_path.startswith(RESERVED_PATH_PREFIXES):
            route_issues += 1
            errors.append(
                ExportIssue(
                    code="EXPORT_RESERVED_ROUTE",
                    severity="error",
                    message="Published page uses a route reserved by the CMS or static build output.",
                    location=f"page:{page_id}",
                    details={"path": normalized_path},
                )
            )

        content = page.get("content") or {}
        media_urls.update(iter_media_urls(content))
        if template == "contact" and _contains_contact_form_block(content):
            warnings.append(
                ExportIssue(
                    code="EXPORT_CONTACT_FORM_STATIC_LIMITATION",
                    severity="warning",
                    message="Contact form sections need a static fallback or external form action for GitHub Pages.",
                    location=f"page:{page_id}",
                    details={"path": normalized_path},
                )
            )

    for path, count in seen_paths.items():
        if count > 1:
            route_issues += 1
            errors.append(
                ExportIssue(
                    code="EXPORT_DUPLICATE_ROUTE",
                    severity="error",
                    message="Multiple published pages resolve to the same route.",
                    location=f"route:{path}",
                    details={"path": path, "count": count},
                )
            )

    for item in media:
        for key in ("file_path", "thumb_path", "preview_path"):
            value = item.get(key)
            if isinstance(value, str) and value.startswith("/media/"):
                media_urls.add(value)

    media_urls.update(iter_media_urls(extra_data))

    existing_bytes = existing_media_size(media_urls, media_root=media_root)

    for url in sorted(media_urls):
        resolved = media_url_to_export_path(url, media_root=media_root)
        if resolved is None or not resolved.exists() or not resolved.is_file():
            missing_media.append(
                MissingMediaFile(
                    url=url,
                    source="page_or_media_reference",
                    resolved_path=str(resolved) if resolved is not None else None,
                )
            )
            errors.append(
                ExportIssue(
                    code="EXPORT_MEDIA_FILE_MISSING",
                    severity="error",
                    message="A published page or media row references a media file that is missing from storage.",
                    location=url,
                    details={"resolved_path": str(resolved) if resolved is not None else None},
                )
            )

    if existing_bytes >= GITHUB_PAGES_WARNING_BYTES:
        warnings.append(
            ExportIssue(
                code="EXPORT_GITHUB_PAGES_SIZE_WARNING",
                severity="warning",
                message="Estimated media size is close to the recommended GitHub Pages size limit.",
                details={"estimated_media_bytes": existing_bytes},
            )
        )

    summary = ExportPreflightSummary(
        published_page_count=len(pages),
        published_media_count=len(media),
        missing_media_count=len(missing_media),
        unsupported_template_count=unsupported_templates,
        route_issue_count=route_issues,
        estimated_media_bytes=existing_bytes,
    )

    return ExportPreflightResult(
        ready=len(errors) == 0,
        summary=summary,
        warnings=warnings,
        errors=errors,
        missing_media=missing_media,
    )


def run_export_preflight_db(db: Session) -> ExportPreflightResult:
    snapshot = build_export_snapshot_db(db)
    return analyze_export_state(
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


def _contains_contact_form_block(value: Any) -> bool:
    if isinstance(value, dict):
        if value.get("type") == "contact_form_block":
            return True
        return any(_contains_contact_form_block(child) for child in value.values())
    if isinstance(value, list | tuple):
        return any(_contains_contact_form_block(child) for child in value)
    return False
