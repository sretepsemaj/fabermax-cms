"""Compare Picture First imports to 33ef491, including a historically configured target.

Both sides use ordinary Python imports in identical copied backend/module environments.
The base is restored from hashed .py.txt sources, never from candidate output goldens.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BASE_COMMIT = "33ef4912b58d478aae84672ffa43018550ba70a4"
BACKEND = Path(__file__).resolve().parents[3]
FIXTURE = BACKEND / "tests/fixtures/import-look-base"


@pytest.mark.parametrize("mode", ["mary", "classic"])
@pytest.mark.parametrize("source", ["live", "saved"])
def test_reader_mapper_and_persisted_semantics_against_frozen_base(tmp_path, mode, source):
    manifest = json.loads((FIXTURE / "manifest.json").read_text())
    assert manifest["base_commit"] == BASE_COMMIT
    outputs = []
    for side in ("base", "candidate"):
        root = tmp_path / side
        backend = root / "backend"
        shutil.copytree(BACKEND, backend, ignore=shutil.ignore_patterns("data", "__pycache__", ".pytest_cache", "import-look-base"))
        # Both import gates draw through exactly the same unchanged frontend and loader.
        (root / "frontend").symlink_to(BACKEND.parent / "frontend", target_is_directory=True)
        if side == "base":
            for relative, digest in manifest["sha256"].items():
                raw = (FIXTURE / (relative + ".txt")).read_bytes()
                assert hashlib.sha256(raw).hexdigest() == digest
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(raw)
        for directory in ("home", "cache", "data"):
            (root / directory).mkdir()
        output = root / "result.json"
        env = {**os.environ, "DATA_DIR": str(root / "data"), "DB_PATH": str(root / "data/test.db"),
               "DATABASE_URL": "sqlite:///" + str(root / "data/test.db"), "ENV": "test",
               "CMS_RUNTIME_LOG_DIR": str(root / "logs"), "CMS_TEST_DATABASE_URL": "",
               "PYTHONPATH": str(backend), "PYTHONDONTWRITEBYTECODE": "1", "ASTRO_TELEMETRY_DISABLED": "1",
               "HOME": str(root / "home"), "VITE_CACHE_DIR": str(root / "cache")}
        result = subprocess.run([sys.executable, "-m", "tests.support.helpers.import_look_compat", mode, source, str(output), side],
                                cwd=backend, env=env, text=True, capture_output=True, timeout=90, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
        outputs.append(json.loads(output.read_text()))
    for key in outputs[0]:
        assert outputs[0][key] == outputs[1][key], key
    if mode == "mary":
        assert not any(page["content_json"].get("opens_as") == "grid" for page in outputs[1]["pages"])
        home = next(page for page in outputs[1]["pages"] if page["path"] == "/")
        assert home["content_json"]["sections"][0]["layout"] == "slot_section.gallery_strip"
        assert any(page["path"] == "/portfolios" for page in outputs[1]["pages"])
    assert outputs[1]["acquired_image_bytes"]
