"""Fail-closed protocol shared by the Node precheck and Astro's safety net."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from app.schemas.export import ExportIssue

MARKER = "PICTURE_FIRST_EXPORT_ISSUE "


class PictureFirstExportFailure(RuntimeError):
    def __init__(self, issues: list[ExportIssue]):
        self.issues = issues
        super().__init__("\n".join(f"{issue.location}: {issue.message}" for issue in issues))


def picture_first_snapshot(snapshot_dir: Path, *, own_look: bool = False) -> bool:
    site = json.loads((snapshot_dir / "site.json").read_text(encoding="utf-8"))
    identity = site.get("site_config", {}).get("identity", {})
    return identity.get("page_design") == "picture_first" and (not own_look or identity.get("look") == "own")


def validate_picture_first_issue(value: object) -> ExportIssue:
    if not isinstance(value, dict) or set(value) != {"code", "severity", "location", "message", "details"}:
        raise ValueError("Invalid Picture First issue envelope")
    if value["code"] != "picture_first_page" or value["severity"] != "error":
        raise ValueError("Invalid Picture First issue kind")
    path, message, details = value["location"], value["message"], value["details"]
    if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or any(c in path for c in "\r\n"):
        raise ValueError("Invalid Picture First issue path")
    if not isinstance(message, str) or not message.strip() or not isinstance(details, dict):
        raise ValueError("Invalid Picture First issue message/details")
    if not isinstance(details.get("technicalMessage"), str):
        raise TypeError("Missing Picture First technicalMessage")
    if set(details) - {"technicalMessage", "sectionPosition", "sectionId", "reasonCode"}:
        raise ValueError("Unknown Picture First issue details")
    if "sectionPosition" in details and (type(details["sectionPosition"]) is not int or details["sectionPosition"] < 1):
        raise ValueError("Invalid Picture First sectionPosition")
    for key in ("sectionId", "reasonCode"):
        if key in details and not isinstance(details[key], str):
            raise ValueError(f"Invalid Picture First {key}")
    return ExportIssue.model_validate(value)


def issues_from_build_output(output: str) -> list[ExportIssue]:
    issues: list[ExportIssue] = []
    for line in output.splitlines():
        if MARKER not in line:
            continue
        payload = line.split(MARKER, 1)[1]
        # Astro may surround the error message with a diagnostic prefix, but the
        # payload itself must remain a valid, complete JSON object on one line.
        issue = validate_picture_first_issue(json.loads(payload))
        if issue not in issues:
            issues.append(issue)
    return issues


def _run_checker(*, frontend: Path, snapshot_dir: Path, base_path: str, public_site_url: str,
                 include_html: bool = False) -> object:
    result = subprocess.run(
        ["node", str(frontend / "src/features/export/checkPictureFirst.mjs"), str(snapshot_dir),
         *(["--include-html"] if include_html else [])],
        cwd=frontend,
        env={**os.environ, "CMS_EXPORT_SNAPSHOT_DIR": str(snapshot_dir), "CMS_LOCAL_DEMO": "false",
             "CMS_EXPORT_BASE_PATH": base_path, "CMS_EXPORT_SITE_URL": public_site_url},
        text=True, capture_output=True, timeout=30, check=False,
    )
    if result.returncode:
        raise RuntimeError(f"Picture First checker failed ({result.returncode}): {result.stderr[-4000:]}")
    return json.loads(result.stdout)


def draw_picture_first(*, frontend: Path, snapshot_dir: Path) -> tuple[list[ExportIssue], dict[str, str]]:
    """Opt-in import protocol. Never accept malformed or missing drawing results."""
    data = _run_checker(frontend=frontend, snapshot_dir=snapshot_dir, base_path="/",
                        public_site_url="https://import.invalid", include_html=True)
    if (not isinstance(data, dict) or set(data) != {"issues", "routes"}
            or not isinstance(data["issues"], list) or not isinstance(data["routes"], dict)):
        raise ValueError("Invalid Picture First checker HTML protocol")
    issues = [validate_picture_first_issue(issue) for issue in data["issues"]]
    for path, html in data["routes"].items():
        if (not isinstance(path, str) or not path.startswith("/") or path.startswith("//")
                or any(c in path for c in "\r\n") or not isinstance(html, str)
                or "<html" not in html.lower() or "</html>" not in html.lower()):
            raise ValueError("Invalid Picture First checker route HTML")
    return issues, data["routes"]


def check_picture_first(*, frontend: Path, snapshot_dir: Path, base_path: str, public_site_url: str) -> None:
    data = _run_checker(frontend=frontend, snapshot_dir=snapshot_dir, base_path=base_path,
                        public_site_url=public_site_url)
    if not isinstance(data, dict) or set(data) != {"issues"} or not isinstance(data["issues"], list):
        raise ValueError("Invalid Picture First checker protocol")
    issues = [validate_picture_first_issue(issue) for issue in data["issues"]]
    if issues:
        raise PictureFirstExportFailure(issues)
