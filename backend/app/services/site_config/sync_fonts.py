"""Mechanically package the authoritative frontend catalogue. Run with --write to refresh."""
import sys
from pathlib import Path


def sync_fonts(*, write: bool = False) -> None:
    here = Path(__file__).resolve().parent
    source = here.parents[3] / "frontend/src/designs/picture-first/fonts.json"
    target = here / "fonts.json"
    if write:
        target.write_bytes(source.read_bytes())
    if target.read_bytes() != source.read_bytes():
        raise ValueError("Font catalogue package is stale: run python -m app.services.site_config.sync_fonts --write")


if __name__ == "__main__":
    sync_fonts(write="--write" in sys.argv)
