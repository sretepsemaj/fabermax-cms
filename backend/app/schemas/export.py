from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

ExportIssueSeverity = Literal["warning", "error"]
ExportRunStatus = Literal["created", "preflight_failed", "blocked", "repo_shaped", "complete", "failed"]


class ExportSettings(BaseModel):
    public_site_url: str | None = None
    base_path: str = "/wendyfostercreative-site"
    target: str = "github_pages"


class ExportIssue(BaseModel):
    code: str
    severity: ExportIssueSeverity
    message: str
    location: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class MissingMediaFile(BaseModel):
    url: str
    source: str
    resolved_path: str | None = None


class ExportPreflightSummary(BaseModel):
    published_page_count: int = 0
    published_media_count: int = 0
    missing_media_count: int = 0
    unsupported_template_count: int = 0
    route_issue_count: int = 0
    estimated_media_bytes: int = 0


class ExportPreflightResult(BaseModel):
    ready: bool
    summary: ExportPreflightSummary
    warnings: list[ExportIssue] = Field(default_factory=list)
    errors: list[ExportIssue] = Field(default_factory=list)
    missing_media: list[MissingMediaFile] = Field(default_factory=list)


class ExportRun(BaseModel):
    id: str
    created_at: datetime
    status: ExportRunStatus
    stage: str
    settings: ExportSettings = Field(default_factory=ExportSettings)
    warnings: list[ExportIssue] = Field(default_factory=list)
    errors: list[ExportIssue] = Field(default_factory=list)
    output_path: str | None = None


class ExportDeployKeyStatus(BaseModel):
    configured: bool = False
    private_key_path: str
    public_key_path: str
    public_key: str | None = None
    fingerprint: str | None = None


class ExportRepoConnection(BaseModel):
    owner: str
    repo: str
    remote_url: str
    branch: str = "main"
    pages_source: str = "root"
    deploy_key: ExportDeployKeyStatus
    ready_for_push: bool = False


class ExportStatus(BaseModel):
    phase: str = "phase_1_export_package"
    build_available: bool = False
    github_available: bool = False
    preflight: ExportPreflightResult
    latest_run: ExportRun | None = None
    repo_connection: ExportRepoConnection


class ExportRepoConnectionData(BaseModel):
    connection: ExportRepoConnection


class ExportPublishResult(BaseModel):
    status: Literal["blocked", "published", "unchanged", "failed"]
    message: str
    blockers: list[str] = Field(default_factory=list)
    run_id: str | None = None
    repo_path: str | None = None
    remote_url: str | None = None
    branch: str = "main"
    commit: str | None = None


class ExportPublishData(BaseModel):
    result: ExportPublishResult


class ExportRunsData(BaseModel):
    items: list[ExportRun] = Field(default_factory=list)


class ExportRunData(BaseModel):
    run: ExportRun
