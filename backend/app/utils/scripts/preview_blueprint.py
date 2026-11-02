"""Build a neutral, local proof of the saved Blueprint family, without a DB.

    .venv/bin/python backend/app/utils/scripts/preview_blueprint.py --screenshots

The result uses /blueprint/ as its base path. It is not deployed or copied
into another site's preview by this command.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prove the saved family without customer content or database access.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--screenshots", action="store_true")
    args = parser.parse_args(argv)
    output = args.output or Path(tempfile.mkdtemp(prefix="blueprint-preview-"))
    with tempfile.TemporaryDirectory(prefix="blueprint-runtime-") as runtime:
        os.environ.update(DATA_DIR=runtime, DB_PATH=runtime + "/unused.db", DATABASE_URL="sqlite:///" + runtime + "/unused.db")
        from app.services.site_demos.blueprint import build_blueprint_preview
        from app.services.site_demos.family_review import review_family

        try:
            dist = build_blueprint_preview(output.resolve(), base_path="/blueprint")
            if args.screenshots:
                review_family(dist, output / "screenshots")
            print(f"Saved family proof: {dist}\nDefinition: {output / 'family.json'}")
        except (OSError, ValueError, RuntimeError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
