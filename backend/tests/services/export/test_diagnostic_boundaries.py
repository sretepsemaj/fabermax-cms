"""Synthetic regressions; no server, publishing calls or third-party test runner.

From backend, run:
  python -B -m tests.services.export.test_diagnostic_boundaries

Runtime data and configuration are isolated before application imports.
"""
from __future__ import annotations

import hashlib
import importlib
import inspect
import io
import json
import os
import tempfile
import unittest
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


class DiagnosticBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        runtime = tempfile.TemporaryDirectory(prefix="cms-diagnostic-boundaries-")
        cls.addClassCleanup(runtime.cleanup)
        root = Path(runtime.name)
        env = patch.dict(os.environ, {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(root),
            "DATA_DIR": str(root / "data"),
            "DB_PATH": str(root / "data" / "app.db"),
            "DATABASE_URL": f"sqlite:///{root / 'data' / 'app.db'}",
            "FABERMAX_DEPLOY_KEY_ROOT": str(root / "keys"),
        }, clear=True)
        env.start()
        cls.addClassCleanup(env.stop)

    def setUp(self) -> None:
        from app.services.export import manifest

        runtime = tempfile.TemporaryDirectory(prefix="cms-diagnostic-case-")
        self.addCleanup(runtime.cleanup)
        self.root = Path(runtime.name)
        self.manifest = manifest
        patches = ExitStack()
        self.addCleanup(patches.close)
        patches.enter_context(patch.object(manifest, "EXPORT_ROOT", self.root / "exports"))
        patches.enter_context(patch.object(manifest, "RUNS_PATH", self.root / "exports" / "runs.json"))

    def test_password_formats_and_malformed_hashes_fail_closed(self) -> None:
        from app.services.auth._passwords import make_password_hash, verify_password

        password = "synthetic-password"
        # Low iteration count is test-only; production defaults are unchanged.
        stored = make_password_hash(password, iterations=2)
        self.assertTrue(verify_password(password, stored))
        self.assertFalse(verify_password("wrong", stored))
        legacy = hashlib.sha256(password.encode()).hexdigest()
        self.assertTrue(verify_password(password, legacy))
        self.assertTrue(verify_password(password, "sha256$" + legacy))
        for malformed in (
            "", "unknown", "pbkdf2_sha256$2$missing",
            "pbkdf2_sha256$not-an-int$YQ$hash", "pbkdf2_sha256$0$YQ$hash",
            "pbkdf2_sha256$-1$YQ$hash", "pbkdf2_sha256$18446744073709551616$YQ$hash",
            "pbkdf2_sha256$2$a$hash", "pbkdf2_sha256$2$é$hash",
        ):
            with self.subTest(stored_hash=malformed):
                self.assertFalse(verify_password(password, malformed))
        with (
            patch("app.services.auth._passwords.pbkdf2_sha256_hash", side_effect=RuntimeError("unexpected")),
            self.assertRaisesRegex(RuntimeError, "unexpected"),
        ):
            verify_password(password, stored)

    def test_corrupt_export_history_is_not_overwritten(self) -> None:
        from app.schemas.export import ExportRun

        self.manifest.RUNS_PATH.parent.mkdir(parents=True)
        new_run = ExportRun(id="new", created_at=datetime(2026, 1, 1, tzinfo=UTC), status="created", stage="test")
        for original in (b"not json", b"{", b"{}", b"[1]", b"[{}]", b"\xff"):
            with self.subTest(original=original):
                self.manifest.RUNS_PATH.write_bytes(original)
                before = self.manifest.RUNS_PATH.stat()
                with self.assertRaises(self.manifest.ExportHistoryError):
                    self.manifest.append_export_run(new_run)
                self.assertEqual(self.manifest.RUNS_PATH.read_bytes(), original)
                self.assertEqual(self.manifest.RUNS_PATH.stat().st_mtime_ns, before.st_mtime_ns)
                self.assertEqual(self.manifest.RUNS_PATH.stat().st_ino, before.st_ino)

    def test_missing_and_legacy_export_history_remain_supported(self) -> None:
        from app.schemas.export import ExportRun

        self.assertEqual(self.manifest.list_export_runs(), [])
        self.manifest.RUNS_PATH.parent.mkdir(parents=True)
        self.manifest.RUNS_PATH.write_text(json.dumps([
            {"id": "legacy", "created_at": "2025-01-01T00:00:00Z", "status": "complete", "stage": "old"},
        ]))
        self.manifest.append_export_run(ExportRun(id="new", created_at=datetime(2026, 1, 1, tzinfo=UTC), status="created", stage="test"))
        runs = self.manifest.list_export_runs()
        self.assertEqual([run.id for run in runs], ["new", "legacy"])
        self.assertIsNone(runs[1].settings.public_site_url)

    def test_unreadable_export_history_is_not_treated_as_empty(self) -> None:
        with (
            patch.object(Path, "read_text", side_effect=PermissionError("synthetic denial")),
            self.assertRaises(self.manifest.ExportHistoryError) as raised,
        ):
            self.manifest.list_export_runs()
        self.assertIsInstance(raised.exception.__cause__, PermissionError)
        self.assertFalse(self.manifest.RUNS_PATH.exists())

    def test_build_failures_keep_stage_records_and_tracebacks(self) -> None:
        from sqlalchemy.orm import Session

        from app.schemas.export import (
            ExportBuildSettings,
            ExportPreflightResult,
            ExportPreflightSummary,
        )
        from app.services.export import builder

        cases = (
            ("write_export_snapshot_files", "snapshot_media_copy", "EXPORT_ARTIFACT_WRITE_FAILED"),
            ("copy_media_urls", "snapshot_media_copy", "EXPORT_ARTIFACT_WRITE_FAILED"),
            ("build_static_astro_export", "static_export_build", "EXPORT_STATIC_BUILD_FAILED"),
            ("shape_static_export_repo", "repo_shape", "EXPORT_REPO_SHAPE_FAILED"),
        )
        for operation, stage, code in cases:
            with self.subTest(operation=operation), ExitStack() as patches:
                patches.enter_context(patch.object(builder, "FRONTEND_ROOT", self.root / "unused-frontend"))
                patches.enter_context(patch.object(builder, "build_export_snapshot_db", return_value={}))
                patches.enter_context(patch.object(builder, "analyze_export_state", return_value=ExportPreflightResult(ready=True, summary=ExportPreflightSummary())))
                for name, value in (("write_export_snapshot_files", {}), ("copy_media_urls", []),
                                    ("build_static_astro_export", None), ("shape_static_export_repo", self.root / "repo")):
                    patches.enter_context(patch.object(builder, name, Mock(return_value=value)))
                error = RuntimeError("synthetic stage failure")
                patches.enter_context(patch.object(builder, operation, side_effect=error))
                with Session() as db, self.assertLogs(builder.logger, level="ERROR") as logs:
                    result = builder.create_static_build_placeholder_db(db, settings=ExportBuildSettings(public_site_url="https://example.test"))
                self.assertEqual(result.status, "failed")
                self.assertEqual(result.stage, stage)
                self.assertEqual(result.errors[0].code, code)
                restored = self.manifest.get_export_run(result.id)
                assert restored is not None
                # Persisted settings deserialize as the historical base model, not BuildSettings.
                self.assertEqual(restored.model_dump(mode="json"), result.model_dump(mode="json"))
                self.assertEqual(len(logs.records), 1)
                record = logs.records[0]
                assert record.exc_info is not None
                self.assertIs(record.exc_info[1], error)
                self.assertIsNotNone(record.exc_info[2])

    def test_page_content_missing_and_explicit_null_remain_distinct(self) -> None:
        from app.cms.templates import content as content_template
        from app.schemas.cms_pages import CmsPageUpdate
        from app.services.cms_pages import _templates

        current = {"preserve": "existing content"}
        # Missing content leaves the stored content alone; explicit null resets it.
        kept = _templates.prepare_update_fields(CmsPageUpdate(template="content"), current_template="content", current_content=current)
        self.assertNotIn("content", kept)
        reset = _templates.prepare_update_fields(CmsPageUpdate(template="content", content=None), current_template="content", current_content=current)
        self.assertEqual(reset["content"], content_template.DEFAULT_CONTENT)

    def test_best_effort_telemetry_cannot_break_requests(self) -> None:
        cases = (
            ("site_config.decide.logging", "log_site_config_decide_payload"),
            ("site_config.decide.logging", "log_site_config_decide_event"),
            ("site_profile.decide.logging", "log_site_profile_decide_payload"),
            ("site_profile.decide.logging", "log_site_profile_decide_event"),
            ("site_config.setup.proposal", "_log_site_config_proposal_payload"),
            ("site_config.setup.proposal", "_log_site_config_proposal_event"),
            ("site_profile.setup.propose", "_log_site_profile_proposal_payload"),
            ("site_profile.setup.propose", "_log_site_profile_proposal_event"),
        )
        for module, function in cases:
            with self.subTest(module=module, function=function):
                target = importlib.import_module("app.services.orion." + module)
                callback = getattr(target, function)
                summary = SimpleNamespace(model_input={}, model_status="synthetic")
                values = {"model_input": {}, "card_summary": summary, "merged_summary": summary,
                          "decision": SimpleNamespace(card_key="synthetic"),
                          "model_result": SimpleNamespace(output={}, status="synthetic", provider="none", model="none", usage={}, error=None)}
                kwargs = {name: values.get(name) for name in inspect.signature(callback).parameters}
                with patch.object(target, "append_orion_runtime_event", side_effect=RuntimeError("synthetic telemetry failure")) as sink:
                    self.assertIsNone(callback(**kwargs))
                sink.assert_called_once()

    def test_model_failure_remains_structured_and_logged(self) -> None:
        from app.services.orion.model import client

        with (
            patch.object(client.config, "ORION_MODEL_ENABLED", True),
            patch.object(client.config, "ORION_MODEL_PROVIDER", "openai"),
            patch.object(client.config, "OPENAI_API_KEY", "synthetic-test-only"),
            patch.object(client, "_post_openai", side_effect=RuntimeError("synthetic model failure")) as post,
            self.assertLogs(client.logger, level="ERROR") as logs,
        ):
            result = client.run_orion_json_model(model_input={})
        post.assert_called_once()
        self.assertEqual(result.status, "error")
        self.assertEqual(result.error, "synthetic model failure")
        self.assertTrue(any(record.exc_info for record in logs.records))

    def test_image_decode_boundary_preserves_http_400_and_valid_images(self) -> None:
        from fastapi import HTTPException
        from PIL import Image

        from app.services.media.images import _processing

        data = io.BytesIO()
        Image.new("RGB", (2, 3), "blue").save(data, "PNG")
        image = _processing.open_uploaded_image(data.getvalue())
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (2, 3))
        with (
            self.assertLogs(_processing.logger, level="ERROR") as logs,
            self.assertRaises(HTTPException) as raised,
        ):
            _processing.open_uploaded_image(b"not an image")
        self.assertEqual(raised.exception.status_code, 400)
        self.assertTrue(any(record.exc_info and "could not be decoded" in record.getMessage() for record in logs.records))


if __name__ == "__main__":
    unittest.main()
