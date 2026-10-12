"""Publish endpoint contract/logging only; the publisher is always mocked.

Run: PYTHONPATH=backend python -B backend/tests/services/export/test_publish_endpoint.py
No credentials, network, Git operations or actual publishing are used.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class PublishEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        runtime = tempfile.TemporaryDirectory(prefix="cms-publish-endpoint-")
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
        # Runtime paths are isolated before importing any application modules.
        from app.api.endpoints.admin import export as endpoint

        cls.endpoint = endpoint

    def test_returned_results_keep_the_existing_envelope(self) -> None:
        for status in ("blocked", "published", "unchanged", "failed"):
            with self.subTest(status=status):
                result = self.endpoint.ExportPublishResult(status=status, message="Synthetic result")
                with patch.object(self.endpoint, "publish_latest_export", return_value=result) as publish, \
                     patch.object(self.endpoint.logger, "exception") as log:
                    response = self.endpoint.post_export_publish(None)
                publish.assert_called_once_with()
                log.assert_not_called()
                self.assertTrue(response.ok)
                self.assertIsNone(response.error)
                assert response.data is not None
                self.assertEqual(response.data.result, result)
                self.assertEqual(response.meta.resource, "admin.export")
                self.assertEqual(response.meta.action, "publish")

    def test_operational_and_unexpected_failures_are_logged_with_tracebacks(self) -> None:
        errors = (
            RuntimeError("Synthetic Git failure"),
            subprocess.TimeoutExpired(["git", "push"], timeout=1),
            PermissionError("Synthetic permission failure"),
            ValueError("Synthetic unexpected failure"),
        )
        for error in errors:
            with self.subTest(error=type(error).__name__):
                with patch.object(self.endpoint, "publish_latest_export", side_effect=error) as publish, \
                     self.assertLogs(self.endpoint.logger, level="ERROR") as logs:
                    response = self.endpoint.post_export_publish(None)
                publish.assert_called_once_with()
                self.assertTrue(response.ok)
                self.assertIsNone(response.error)
                assert response.data is not None
                self.assertEqual(response.data.result.status, "failed")
                self.assertEqual(response.data.result.message, str(error))
                self.assertEqual(response.data.result.blockers, [str(error)])
                self.assertEqual(len(logs.records), 1)
                record = logs.records[0]
                self.assertEqual(record.getMessage(), "Export publication failed")
                assert record.exc_info is not None
                self.assertIs(record.exc_info[1], error)
                self.assertIsNotNone(record.exc_info[2])

    def test_process_control_exceptions_are_not_swallowed(self) -> None:
        for error in (KeyboardInterrupt(), SystemExit(1)):
            with self.subTest(error=type(error).__name__):
                with (
                    patch.object(self.endpoint, "publish_latest_export", side_effect=error),
                    patch.object(self.endpoint.logger, "exception") as log,
                    self.assertRaises(type(error)),
                ):
                    self.endpoint.post_export_publish(None)
                log.assert_not_called()


if __name__ == "__main__":
    unittest.main()
