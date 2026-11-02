"""Build the fictional roofing demo locally; no database, import or deployment.

    .venv/bin/python backend/app/utils/scripts/build_roofing_demo.py --screenshots
    .venv/bin/python backend/app/utils/scripts/build_roofing_demo.py --output /tmp/roofing-review --serve
    .venv/bin/python backend/app/utils/scripts/build_roofing_demo.py --output /tmp/roofing-review --serve-existing

Output must be empty for a build. The server binds ONLY to 127.0.0.1. To
view it from another machine, use an SSH tunnel rather than publishing it.
Deleting the output folder does not delete the fixtures or shared designs.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
import threading
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a fictional roofing demo, never a customer site.")
    parser.add_argument("--output", type=Path, help="An empty output directory; defaults to a new temporary folder.")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--serve", action="store_true", help="Build, then serve only on 127.0.0.1.")
    parser.add_argument("--serve-existing", action="store_true", help="Serve an already-built demo from --output without modifying it.")
    parser.add_argument("--screenshots", action="store_true", help="Take phone/desktop screenshots and run browser checks.")
    args = parser.parse_args(argv)
    if not 1024 <= args.port <= 65535:
        parser.error("--port must be between 1024 and 65535")
    if args.serve_existing and (not args.output or args.serve):
        parser.error("--serve-existing requires --output and cannot be combined with --serve")
    workspace = (args.output or Path(tempfile.mkdtemp(prefix="fabermax-roofing-demo-"))).resolve()
    # No environment file is loaded. Even imported database configuration must
    # point away from real data, though this workflow never opens a session.
    runtime = tempfile.TemporaryDirectory(prefix="fabermax-demo-runtime-")
    runtime_path = Path(runtime.name)
    os.environ.update({"DATA_DIR": str(runtime_path), "DB_PATH": str(runtime_path / "demo.db"),
                       "DATABASE_URL": f"sqlite:///{runtime_path / 'demo.db'}"})
    from app.services.site_demos.roofing.build import build_demo
    from app.services.site_demos.roofing.scenes import review_scenes
    from app.services.site_demos.roofing.screenshots import screenshot_demo
    from app.services.site_demos.serve import local_server

    try:
        if args.serve_existing:
            dist = workspace / "dist"
            if not (workspace / "review.json").is_file() or not (dist / "index.html").is_file():
                raise ValueError("This directory does not contain a built roofing demonstration")
        else:
            dist = build_demo(workspace, port=args.port)
        print(f"Local demonstration: {dist}", flush=True)
        print(f"Content and metadata checks: {workspace / 'review.json'}", flush=True)
        if args.screenshots:
            screenshot_demo(dist, workspace / "screenshots")
            if 'data-scene-root' in (dist / "index.html").read_text():
                review_scenes(dist, workspace / "screenshots")
            print(f"Browser checks and screenshots: {workspace / 'screenshots'}", flush=True)
        if args.serve or args.serve_existing:
            with local_server(dist, port=args.port) as origin:
                print(f"Private local preview: {origin} (Ctrl+C to stop)", flush=True)
                threading.Event().wait()
    except KeyboardInterrupt:
        return 0
    except (OSError, RuntimeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    finally:
        runtime.cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
