from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.api.errors import ApiException
from app.db import get_db
from app.schemas.api_response import ApiAction, ApiListData, ApiMeta, ApiResponse
from app.schemas.export import (
    ExportBuildSettings,
    ExportPreflightResult,
    ExportPublishData,
    ExportRepoConnectionData,
    ExportRepositoryCheckData,
    ExportRepositoryUpdate,
    ExportRun,
    ExportRunData,
    ExportStatus,
)
from app.services.export import get_export_status_db
from app.services.export.builder import create_static_build_placeholder_db
from app.services.export.connection import ensure_deploy_key
from app.services.export.manifest import get_export_run, list_export_runs
from app.services.export.preflight import run_export_preflight_db
from app.services.export.publisher import ExportPublishError, publish_latest_export
from app.services.export.repository import check_publish_target, set_publish_target
from app.services.export.targets import get_publish_target

logger = logging.getLogger(__name__)
router = APIRouter()

RESOURCE = "admin.export"


def export_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


@router.get(
    "/status",
    response_model=ApiResponse[ExportStatus],
    summary="Get export status",
    name="admin.export:status",
)
def get_export_status(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportStatus]:
    status_data = get_export_status_db(db)
    return ApiResponse(
        ok=True,
        data=status_data,
        meta=export_meta("status"),
        error=None,
    )


@router.post(
    "/preflight",
    response_model=ApiResponse[ExportPreflightResult],
    summary="Run export preflight",
    name="admin.export:preflight",
)
def post_export_preflight(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportPreflightResult]:
    result = run_export_preflight_db(db)
    return ApiResponse(
        ok=True,
        data=result,
        meta=export_meta("preflight"),
        error=None,
    )


@router.post(
    "/deploy-key",
    response_model=ApiResponse[ExportRepoConnectionData],
    summary="Create or read the export deploy key",
    name="admin.export:create",
)
def post_export_deploy_key(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportRepoConnectionData]:
    connection = ensure_deploy_key(get_publish_target(db))
    return ApiResponse(
        ok=True,
        data=ExportRepoConnectionData(connection=connection),
        meta=export_meta("create"),
        error=None,
    )


@router.put(
    "/repository",
    response_model=ApiResponse[ExportRepoConnectionData],
    summary="Set the GitHub repository this site publishes to",
    name="admin.export:update",
)
def put_export_repository(
    payload: ExportRepositoryUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportRepoConnectionData]:
    connection = set_publish_target(db, payload.repository)
    return ApiResponse(
        ok=True,
        data=ExportRepoConnectionData(connection=connection),
        meta=export_meta("update"),
        error=None,
    )


@router.post(
    "/repository/check",
    response_model=ApiResponse[ExportRepositoryCheckData],
    summary="Check that the deploy key can reach the repository",
    name="admin.export:status",
)
def post_export_repository_check(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportRepositoryCheckData]:
    result = check_publish_target(db)
    return ApiResponse(
        ok=True,
        data=ExportRepositoryCheckData(result=result),
        meta=export_meta("status"),
        error=None,
    )


@router.post(
    "/publish",
    response_model=ApiResponse[ExportPublishData],
    summary="Publish latest shaped export to customer repo",
    name="admin.export:publish",
)
def post_export_publish(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportPublishData]:
    try:
        result = publish_latest_export(db)
    except ExportPublishError as exc:
        logger.exception("Export publication failed")
        raise ApiException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            resource=RESOURCE,
            action="publish",
            code="ADMIN_EXPORT_PUBLISH_FAILED",
            message=exc.public_message,
        ) from exc
    except Exception as exc:
        # Raw errors can carry git output, remote URLs and server paths: log only.
        logger.exception("Export publication failed")
        raise ApiException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            resource=RESOURCE,
            action="publish",
            code="ADMIN_EXPORT_PUBLISH_FAILED",
            message="Publishing to GitHub failed. The details are in the server log.",
        ) from exc
    return ApiResponse(
        ok=True,
        data=ExportPublishData(result=result),
        meta=export_meta("publish"),
        error=None,
    )


@router.post(
    "/build",
    response_model=ApiResponse[ExportRunData],
    summary="Create export build run placeholder",
    name="admin.export:build",
)
def post_export_build(
    settings: ExportBuildSettings,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportRunData]:
    run = create_static_build_placeholder_db(db, settings=settings)
    return ApiResponse(
        ok=True,
        data=ExportRunData(run=run),
        meta=export_meta("build"),
        error=None,
    )


@router.get(
    "/runs",
    response_model=ApiResponse[ApiListData[ExportRun]],
    summary="List export runs",
    name="admin.export:list",
)
def get_export_runs(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[ExportRun]]:
    runs = list_export_runs(db)
    return ApiResponse(
        ok=True,
        data=ApiListData(items=runs),
        meta=export_meta("list", count=len(runs)),
        error=None,
    )


@router.get(
    "/runs/{run_id}",
    response_model=ApiResponse[ExportRunData],
    summary="Get export run",
    name="admin.export:get",
)
def get_export_run_by_id(
    run_id: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ExportRunData]:
    run = get_export_run(db, run_id)
    if run is None:
        raise ApiException(
            status_code=status.HTTP_404_NOT_FOUND,
            resource=RESOURCE,
            action="get",
            code="ADMIN_EXPORT_RUN_NOT_FOUND",
            message="Export run not found",
        )

    return ApiResponse(
        ok=True,
        data=ExportRunData(run=run),
        meta=export_meta("get"),
        error=None,
    )
