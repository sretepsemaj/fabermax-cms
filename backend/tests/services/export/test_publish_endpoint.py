"""Export endpoint contract, logging, and wording; Git operations are always mocked.

Run: PYTHONPATH=backend python -B backend/tests/services/export/test_publish_endpoint.py
No credentials, network, Git operations or actual publishing are used.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, cast
from unittest.mock import patch

if TYPE_CHECKING:
    from sqlalchemy.orm import Session


# The endpoint only passes the session through to the mocked publisher.
FAKE_DB = cast("Session", object())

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
        from app.schemas.export import ExportPublishResult

        for status in ("blocked", "published", "unchanged"):
            with self.subTest(status=status):
                result = ExportPublishResult(status=status, message="Synthetic result")
                with patch.object(self.endpoint, "publish_latest_export", return_value=result) as publish, \
                     patch.object(self.endpoint.logger, "exception") as log:
                    response = self.endpoint.post_export_publish(None, FAKE_DB)
                publish.assert_called_once_with(FAKE_DB)
                log.assert_not_called()
                self.assertTrue(response.ok)
                self.assertIsNone(response.error)
                assert response.data is not None
                self.assertEqual(response.data.result, result)
                self.assertEqual(response.meta.resource, "admin.export")
                self.assertEqual(response.meta.action, "publish")

    def test_operational_and_unexpected_failures_are_logged_with_tracebacks(self) -> None:
        from app.api.errors import ApiException
        from app.services.export.publisher import ExportPublishError

        errors = (
            (ExportPublishError("Safe publish message", detail="Synthetic Git failure"), 502, "Safe publish message"),
            (RuntimeError("Synthetic Git failure"), 500, None),
            (subprocess.TimeoutExpired(["git", "push"], timeout=1), 500, None),
            (PermissionError("Synthetic permission failure"), 500, None),
            (ValueError("Synthetic unexpected failure"), 500, None),
        )
        for error, status_code, public_message in errors:
            with self.subTest(error=type(error).__name__):
                with patch.object(self.endpoint, "publish_latest_export", side_effect=error) as publish, \
                     self.assertLogs(self.endpoint.logger, level="ERROR") as logs, \
                     self.assertRaises(ApiException) as raised:
                    self.endpoint.post_export_publish(None, FAKE_DB)
                publish.assert_called_once_with(FAKE_DB)
                self.assertEqual(raised.exception.status_code, status_code)
                response = raised.exception.response
                self.assertFalse(response.ok)
                assert response.error is not None
                self.assertEqual(response.error.code, "ADMIN_EXPORT_PUBLISH_FAILED")
                self.assertNotIn("Synthetic", response.error.message.replace("Safe publish message", ""))
                if public_message is not None:
                    self.assertEqual(response.error.message, public_message)
                self.assertEqual(len(logs.records), 1)
                record = logs.records[0]
                self.assertEqual(record.getMessage(), "Export publication failed")
                assert record.exc_info is not None
                self.assertIs(record.exc_info[1], error)
                self.assertIsNotNone(record.exc_info[2])

    def test_push_messages_do_not_claim_pages_deployment(self) -> None:
        from app.services.export import publisher

        root = Path(os.environ['DATA_DIR']) / 'synthetic-build'
        run = publisher.ExportRun(id='synthetic', created_at=datetime.now(UTC), status='repo_shaped',
                                  stage='github_publish_not_implemented', output_path=str(root))
        for changed in (False, True):
            with self.subTest(changed=changed), \
                 patch.object(publisher, '_git_env', return_value={}), \
                 patch.object(publisher, '_replace_tree'), \
                 patch.object(publisher, '_run_git', return_value='synthetic-commit') as git, \
                 patch.object(publisher.subprocess, 'run', return_value=subprocess.CompletedProcess([], int(changed))):
                result = publisher.push_repo_to_remote(run=run, repo_path=root / 'repo',
                                                       remote_url='/synthetic/customer.git',
                                                       private_key_path=root / 'unused-key', branch='main')
                self.assertEqual(result.status, 'published' if changed else 'unchanged')
                self.assertIn('Check GitHub Pages for deployment status.', result.message)
                self.assertNotIn('deployed', result.message.lower())
                pushed = any(call.args[0] == ['git', 'push', 'origin', 'main'] for call in git.call_args_list)
                self.assertEqual(pushed, changed)
                if not changed:
                    self.assertIn('No new commit was pushed.', result.message)

    def test_export_labels_and_translations_match_the_push_boundary(self) -> None:
        repo = Path(__file__).resolve().parents[4]
        i18n = repo / 'backend/app/i18n'
        english = json.loads((i18n / 'en/admin/export.json').read_text())
        german = json.loads((i18n / 'de/admin/export.json').read_text())
        self.assertEqual(english.keys(), german.keys())
        # The page and its cards together carry every label.
        frontend = repo / 'frontend/src'
        sources = [frontend / 'admin/publish/admin/PublishScreen.astro', *sorted((frontend / 'admin/publish/admin/components').glob('*.astro'))]
        page = '\n'.join(source.read_text() for source in sources)
        for key, value in english.items():
            self.assertIn(f"t('{key}', '{value}')", page, key)
        self.assertEqual(english['admin.export.deploy.button'], 'Publish')
        for locale in ('en', 'de'):
            dashboard = json.loads((i18n / locale / 'admin/index/export.json').read_text())
            self.assertNotIn('Export & Deploy', dashboard.values())
        # Publishing pushes the last build; the screen says to build again after a change.
        self.assertIn('Build again after any change', page)

    def test_process_control_exceptions_are_not_swallowed(self) -> None:
        for error in (KeyboardInterrupt(), SystemExit(1)):
            with self.subTest(error=type(error).__name__):
                with (
                    patch.object(self.endpoint, "publish_latest_export", side_effect=error),
                    patch.object(self.endpoint.logger, "exception") as log,
                    self.assertRaises(type(error)),
                ):
                    self.endpoint.post_export_publish(None, FAKE_DB)
                log.assert_not_called()


if __name__ == "__main__":
    unittest.main()
