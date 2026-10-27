"""Local settings for the command-line scripts, the same ones `make backend` uses.

Run by hand, a script would otherwise fall back to the SQLite file and miss
ADMIN_SESSION_PEPPER, so its invites and sessions would not match the app's.
Reads .env.local and .env.keys from the repository root. A variable already
set in the environment wins, empty values are skipped, and relative
DATA_DIR and DB_PATH are taken from the repository root. Nothing is printed.
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
ENV_FILES = (".env.local", ".env.keys")
PATH_KEYS = frozenset({"DATA_DIR", "DB_PATH"})


def load_local_env(root: Path = REPO_ROOT) -> None:
    for name in ENV_FILES:
        path = root / name
        if not path.is_file():
            continue
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key, value = key.removeprefix("export ").strip(), value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            if not value or key in os.environ:
                continue
            if key in PATH_KEYS and not Path(value).is_absolute():
                value = str(root / value)
            os.environ[key] = value
