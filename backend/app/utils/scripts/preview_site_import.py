"""Capture a public website, then build an offline, local-only redesign review.

Raw source, customer copy, assets and proposals belong in a PRIVATE workspace,
never in the template library. No environment file, database or publish run.

  preview_site_import.py capture https://example.com --output /tmp/source-review
  preview_site_import.py build --capture /tmp/source-review --plan /tmp/plan.json --output /tmp/redesign --screenshots
  preview_site_import.py serve --output /tmp/redesign
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import threading
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Private source-based migration experiment; no public deployment.")
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser("capture")
    capture.add_argument("source")
    capture.add_argument("--output", type=Path, required=True)
    capture.add_argument("--max-pages", type=int, default=100)
    capture.add_argument("--max-images", type=int, default=120)
    build = commands.add_parser("build")
    build.add_argument("--capture", type=Path, required=True)
    build.add_argument("--plan", type=Path, required=True)
    build.add_argument("--output", type=Path, required=True)
    build.add_argument("--port", type=int, default=8787)
    build.add_argument("--screenshots", action="store_true")
    serve = commands.add_parser("serve")
    serve.add_argument("--output", type=Path, required=True)
    serve.add_argument("--port", type=int, default=8787)
    args = parser.parse_args(argv)
    # Imported configuration must never point at a real database, even though
    # none of these operations opens a database session.
    with tempfile.TemporaryDirectory(prefix="private-import-runtime-") as runtime:
        os.environ.update(DATA_DIR=runtime, DB_PATH=runtime + "/unused.db", DATABASE_URL="sqlite:///" + runtime + "/unused.db")
        from app.services.site_demos.serve import local_server
        from app.services.site_import.web.browser import review_in_browser
        from app.services.site_import.web.build import build_preview
        from app.services.site_import.web.capture import capture_site
        from app.services.site_import.web.media import capture_images
        from app.services.site_import.web.proposal import Proposal

        try:
            output = args.output.resolve()
            if args.command == "capture":
                output.mkdir(parents=True, exist_ok=False, mode=0o700)
                data = capture_site(args.source, output, max_pages=args.max_pages, progress=lambda line: print(line, flush=True))
                images = capture_images(data, output, limit=args.max_images)
                print(f"Captured {len(data['pages'])} pages; {len(images)} image references inventoried. Private files: {output}")
            elif args.command == "build":
                proposal = Proposal.model_validate_json(args.plan.read_text())
                dist = build_preview(args.capture.resolve(), output, proposal, port=args.port)
                if args.screenshots:
                    # Deliberately sample representative pages; offline checks
                    # cover every imported page, and the report states the scope.
                    top = [entry.path for entry in proposal.navigation if not entry.parent]
                    children = [entry.path for entry in proposal.navigation if entry.parent]
                    articles = [path for edit in proposal.pages.values() for path in edit.index_paths[:1]]
                    paths = list(dict.fromkeys(["/", *top[:5], *articles[:1], *children[:1], *proposal.pages]))[:8]
                    review_in_browser(dist, paths, output / "screenshots")
                print(f"Private preview: {dist}\nOriginal/proposed comparison: /_review/", flush=True)
            else:
                if not 1024 <= args.port <= 65535:
                    raise ValueError("Choose a local port between 1024 and 65535")
                checks = json.loads((output / "checks.json").read_text())
                if not checks.get("passed"):
                    raise ValueError("Refusing to serve a preview that failed its safety checks")
                with local_server(output / "dist", port=args.port) as origin:
                    print(f"Private loopback preview: {origin} (Ctrl+C to stop)", flush=True)
                    threading.Event().wait()
        except KeyboardInterrupt:
            return 0
        except (OSError, ValueError, RuntimeError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
