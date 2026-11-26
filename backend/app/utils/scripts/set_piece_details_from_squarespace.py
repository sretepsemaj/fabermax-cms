"""Recover details from local gallery JSON; no network access. Dry-run by default."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == '__main__':
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.db import SessionLocal  # noqa: E402
from app.services.media.squarespace_recovery import recover_details_db  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', required=True)
    parser.add_argument('--folder', required=True, type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args(argv)
    if not args.folder.is_dir():
        parser.error('--folder must be an existing directory')
    try:
        with SessionLocal() as db:
            report = recover_details_db(db, args.site, args.folder, apply=args.apply)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
