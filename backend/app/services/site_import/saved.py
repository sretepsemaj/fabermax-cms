"""Read-only acquisition from an earlier import run (IMP-SAV-1).

Only unlisted binary assets may use HTTP. Successful acquisitions stay in memory
so preflight and the writer use the same bytes, even if the source disappears.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from app.services.site_import.fetch import _MAX_BYTES, HttpFetcher, ImportFetchError
from app.services.site_import.squarespace.reader import site_base_url


def _address(url: str) -> str:
    return urlunsplit(urlsplit(url)._replace(query=""))


class SavedFetcher:
    def __init__(self, run_folder: Path) -> None:
        self.run_folder = run_folder
        self._entries: dict[str, tuple[Path, str]] | None = None
        self._files: dict[str, tuple[bytes, str | None]] = {}
        self._http: HttpFetcher | None = None

    def get_text(self, url: str) -> str:
        path = self.run_folder / "raw" / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".txt")
        try:
            # newline="" is important: the body is a saved answer, not lines to normalize.
            with path.open(encoding="utf-8", newline="") as stream:
                header = stream.readline().removesuffix("\n").removesuffix("\r")
                if header != url:
                    raise ImportFetchError(f"{url} is not in the saved copy: URL header mismatch in {path}")
                return stream.read()
        except (OSError, UnicodeError) as exc:
            raise ImportFetchError(f"{url} is not in the saved copy or cannot be read at {path}: {exc}") from exc

    def _manifest_entries(self) -> dict[str, tuple[Path, str]]:
        if self._entries is not None:
            return self._entries
        entries: dict[str, tuple[Path, str]] = {}
        for folder, key in (("pictures", "downloaded"), ("documents", "documents")):
            directory = self.run_folder / folder
            manifest = directory / "manifest.json"
            try:
                text = manifest.read_text(encoding="utf-8")
            except FileNotFoundError:
                continue
            except (OSError, UnicodeError) as exc:
                raise ImportFetchError(f"Cannot read saved manifest {manifest}: {exc}") from exc
            try:
                data = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ImportFetchError(f"Malformed saved manifest {manifest}: {exc}") from exc
            if not isinstance(data, dict) or not isinstance(data.get(key), list):
                raise ImportFetchError(f"Malformed saved manifest {manifest}: expected a {key} list")
            for entry in data[key]:
                if (not isinstance(entry, dict) or not isinstance(entry.get("source"), str)
                        or not entry["source"] or not isinstance(entry.get("file"), str) or not entry["file"]):
                    raise ImportFetchError(f"Malformed saved manifest {manifest}: each entry needs source and file strings")
                try:
                    parts = urlsplit(entry["source"])
                    if parts.scheme not in {"http", "https"} or not parts.hostname:
                        raise ValueError("source must be an HTTP(S) address")
                    address = _address(entry["source"])
                except ValueError as exc:
                    raise ImportFetchError(f"Malformed source in saved manifest {manifest}: {exc}") from exc
                if address in entries:
                    raise ImportFetchError(f"Ambiguous saved manifest {manifest}: duplicate source {address}")
                entries[address] = (directory, entry["file"])
        self._entries = entries
        return entries

    def get_file(self, url: str, *, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]:
        address = _address(url)
        if address not in self._files:
            try:
                entry = self._manifest_entries().get(address)
                if entry is None:
                    # get_file never writes raw files; never call this dependency's get_text.
                    if self._http is None:
                        self._http = HttpFetcher(self.run_folder / "raw")
                    result = self._http.get_file(url, max_bytes=max_bytes)
                else:
                    directory, name = entry
                    relative = Path(name)
                    if relative.is_absolute() or ".." in relative.parts:
                        raise ImportFetchError(f"Unsafe saved filename: {name}")
                    path = directory / relative
                    try:
                        resolved, root = path.resolve(), directory.resolve()
                    except (OSError, ValueError, RuntimeError) as exc:
                        # Path.resolve raises RuntimeError for symlink loops on Python 3.12.
                        raise ImportFetchError(f"Cannot resolve saved file {path}: {exc}") from exc
                    if not resolved.is_relative_to(root):
                        raise ImportFetchError(f"Saved file escapes {directory}: {name}")
                    try:
                        with path.open("rb") as stream:
                            body = stream.read(max_bytes + 1)
                    except (OSError, ValueError) as exc:
                        raise ImportFetchError(f"Cannot read saved file {path}: {exc}") from exc
                    result = body, mimetypes.guess_type(name)[0]
                self._check_size(url, result[0], max_bytes)
                self._files[address] = result
            except ImportFetchError as exc:
                raise ImportFetchError(f"Could not acquire {url}: {exc}") from exc
        result = self._files[address]
        self._check_size(url, result[0], max_bytes)
        return result

    @staticmethod
    def _check_size(url: str, body: bytes, max_bytes: int) -> None:
        if len(body) > max_bytes:
            raise ImportFetchError(f"{url} is larger than the allowed {max_bytes} bytes")


def saved_source_url(run_folder: Path) -> str:
    """Use the old plan only for its origin; the importer still rereads raw pages."""
    plan_path = run_folder / "plan.json"
    plan_problem = ""
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        plan = {}
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        # The old plan is optional metadata, not the saved site. Try the raw
        # sitemap even when this metadata is damaged or unreadable.
        plan = {}
        plan_problem = f" (plan could not be read: {exc})"
    source = plan.get("source_url") if isinstance(plan, dict) else None
    if isinstance(source, str) and source.strip():
        try:
            return site_base_url(source)
        except ValueError:
            pass
    try:
        for path in sorted((run_folder / "raw").glob("*.txt")):
            with path.open(encoding="utf-8", newline="") as stream:
                url = stream.readline().rstrip("\r\n")
            try:
                parts = urlsplit(url)
                if parts.path == "/sitemap.xml" and parts.scheme in {"http", "https"} and parts.hostname:
                    return site_base_url(url)
            except ValueError:
                continue
    except (OSError, UnicodeError) as exc:
        raise ImportFetchError(f"Cannot read saved sitemap source in {run_folder}: {exc}") from exc
    raise ImportFetchError(f"No usable source_url in {plan_path} or raw sitemap.xml URL in {run_folder}{plan_problem}")
