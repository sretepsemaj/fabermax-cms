from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Pretty-print Orion JSONL runtime logs with simple filters.",
        epilog=(
            "Tip:\n"
            "  `make orion-log` reads today's log for a site; see the Makefile for its options.\n"
            "  Example direct use:\n"
            "    python3 backend/app/utils/scripts/view_orion_log.py "
            "logs/runtime/orion/site_profile/setup/decide/service/2026-06-13.jsonl --last 1"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "logfile",
        help="Path to a JSONL log file.",
    )
    parser.add_argument(
        "--last",
        type=int,
        default=1,
        help="Show the last N matching events. Default: 1",
    )
    parser.add_argument(
        "--request-id",
        dest="request_id",
        help="Filter events by request_id.",
    )
    parser.add_argument(
        "--event-type",
        dest="event_type",
        help="Filter events by event_type.",
    )
    return parser


def load_events(logfile: Path) -> list[dict[str, Any]]:
    if not logfile.exists():
        raise FileNotFoundError(f"Log file not found: {logfile}")
    if not logfile.is_file():
        raise ValueError(f"Path is not a file: {logfile}")

    events: list[dict[str, Any]] = []
    for line_number, raw_line in enumerate(logfile.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
        if isinstance(parsed, dict):
            events.append(parsed)
    return events


def filter_events(
    events: list[dict[str, Any]],
    *,
    request_id: str | None,
    event_type: str | None,
) -> list[dict[str, Any]]:
    filtered = events
    if request_id:
        filtered = [event for event in filtered if event.get("request_id") == request_id]
    if event_type:
        filtered = [event for event in filtered if event.get("event_type") == event_type]
    return filtered


def print_events(events: list[dict[str, Any]]) -> None:
    for index, event in enumerate(events):
        if index:
            print("\n" + ("-" * 80) + "\n")
        print(json.dumps(event, indent=2, ensure_ascii=False, sort_keys=True))


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    logfile = Path(args.logfile).expanduser().resolve()
    try:
        events = load_events(logfile)
        filtered = filter_events(
            events,
            request_id=args.request_id,
            event_type=args.event_type,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if not filtered:
        print("No matching log events found.", file=sys.stderr)
        return 1

    last_count = max(1, args.last)
    print_events(filtered[-last_count:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
