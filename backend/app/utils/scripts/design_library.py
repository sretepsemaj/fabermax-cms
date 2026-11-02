"""List saved design families/starters, without loading environment files or a DB.

    .venv/bin/python backend/app/utils/scripts/design_library.py
    .venv/bin/python backend/app/utils/scripts/design_library.py --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.site_starters.catalog import starter_catalog  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Browse the reusable design wardrobe; no customer data is read.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    catalog = starter_catalog()
    if args.json:
        print(json.dumps(catalog, indent=2))
        return 0
    for starter in catalog:
        family = starter["family"]
        print(f"{starter['label']} [{starter['key']}]")
        if family:
            print(f"  Family: {family['label']} v{family['version']}")
            print(f"  Header: {family['header']['layout_preset']} / Footer: {family['footer']['layout_preset']}")
        for page in starter["pages"]:
            sections = " → ".join(f"{s['layout'].removeprefix('slot_section.')}:{s['variant']}" for s in page["sections"])
            print(f"  {page['path']}: {sections or page['template']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
