from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Literal
from urllib.parse import unquote, urlsplit

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_validator

ExportIssueSeverity = Literal["warning", "error"]
ExportRunStatus = Literal["created", "preflight_failed", "blocked", "repo_shaped", "complete", "failed"]


class ExportSettings(BaseModel):
    public_site_url: str | None = None
    base_path: str = "/"
    target: str = "github_pages"


class ExportBuildSettings(ExportSettings):
    """Strict new-build input; ExportSettings remains readable for historical runs."""
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    public_site_url: str = Field(...)

    @field_validator("public_site_url")
    @classmethod
    def validate_origin(cls, value: str) -> str:
        value = value.strip()
        message = "public_site_url must be an absolute HTTP(S) origin without credentials, path, query, or fragment"
        try:
            url = urlsplit(value)
            _ = url.port  # Validate malformed or out-of-range ports.
        except ValueError as exc:
            raise ValueError(message) from exc
        if (url.scheme not in {"http", "https"} or not url.hostname
                or url.username is not None or url.password is not None
                or url.path not in {"", "/"} or "?" in value or "#" in value
                or "\\" in value or "%" in url.netloc
                or any(char.isspace() or ord(char) < 32 for char in value)):
            raise ValueError(message)
        return str(AnyHttpUrl(value)).rstrip("/")

    @field_validator("base_path")
    @classmethod
    def validate_base(cls, value: str) -> str:
        value = value.strip()
        decoded = value
        # Reject encoded separators/traversal too, including nested encoding.
        while True:
            expanded = unquote(decoded)
            if expanded == decoded:
                break
            decoded = expanded
        if (decoded.startswith("//") or re.match(r"^[a-z][a-z0-9+.-]*:", decoded, re.IGNORECASE)
                or any(char in decoded for char in "\\?#:")
                or any(char.isspace() or ord(char) < 32 for char in decoded)
                or any(part in {".", ".."} for part in decoded.split("/"))
                or "%" in value):
            raise ValueError("base_path must be a deployment path without URL, traversal, backslash, query, or fragment")
        return "/" + "/".join(part for part in value.split("/") if part)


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


class ExportRunData(BaseModel):
    run: ExportRun


# A GitHub account name, then a repository name, as GitHub allows them.
_GITHUB_REPOSITORY = re.compile(
    r"(?P<owner>[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?)/(?P<repo>[A-Za-z0-9._-]{1,100})"
)
# The forms people paste: the page address, the clone addresses, or owner/repo.
_GITHUB_PREFIXES = ("https://github.com/", "http://github.com/", "https://www.github.com/", "github.com/", "git@github.com:")


class ExportRepositoryUpdate(BaseModel):
    """Body for PUT /admin/v1/export/repository: the site's GitHub repository."""
    model_config = ConfigDict(extra="forbid")

    repository: str = Field(..., min_length=3, max_length=300)

    @field_validator("repository")
    @classmethod
    def normalize_repository(cls, value: str) -> str:
        """Any common form of a GitHub repository address, as owner/repo."""
        text = value.strip()
        for prefix in _GITHUB_PREFIXES:
            if text.lower().startswith(prefix):
                text = text[len(prefix):]
                break
        text = text.rstrip("/")
        text = text.removesuffix(".git")
        match = _GITHUB_REPOSITORY.fullmatch(text)
        if match is None or match["repo"] in {".", ".."}:
            raise ValueError("repository must be a GitHub repository, such as https://github.com/owner/name")
        return f"{match['owner']}/{match['repo']}"


class ExportRepositoryCheck(BaseModel):
    reachable: bool
    message: str


class ExportRepositoryCheckData(BaseModel):
    result: ExportRepositoryCheck
