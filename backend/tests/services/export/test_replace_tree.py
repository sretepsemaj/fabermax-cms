from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


def snapshot(root: Path) -> dict:
    """Include metadata to detect rewrites as well as content changes."""
    return {
        str(path.relative_to(root)): (
            path.is_dir(),
            None if path.is_dir() else path.read_bytes(),
            path.stat().st_mode,
            path.stat().st_mtime_ns,
            path.stat().st_ino,
        )
        for path in [root, *root.rglob("*")]
    }


class ReplaceTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        runtime = tempfile.TemporaryDirectory(prefix="cms-replace-tree-runtime-")
        cls.addClassCleanup(runtime.cleanup)
        root = Path(runtime.name)
        env = patch.dict(os.environ, {
            "DATA_DIR": str(root / "data"),
            "DB_PATH": str(root / "data" / "app.db"),
            "DATABASE_URL": f"sqlite:///{root / 'data' / 'app.db'}",
            "FABERMAX_DEPLOY_KEY_ROOT": str(root / "secrets" / "ssh"),
        })
        env.start()
        cls.addClassCleanup(env.stop)
        # Runtime paths must be isolated before importing CMS modules.
        from app.services.export.publisher import _replace_tree

        cls.replace_tree = staticmethod(_replace_tree)

    def make_trees(self, root: Path) -> tuple[Path, Path]:
        source, target = root / "source", root / "target"
        source.mkdir()
        target.mkdir()
        for tree in (source, target):
            (tree / ".git").mkdir()
            (tree / ".git" / "config").write_bytes(tree.name.encode())
            (tree / "assets").mkdir()
        (target / "index.html").write_bytes(b"old page")
        (target / "stale.txt").write_bytes(b"stale file")
        (target / "assets" / "stale.css").write_bytes(b"stale asset")
        (target / "old-directory").mkdir()
        (target / "old-directory" / "nested.txt").write_bytes(b"stale nested file")
        (target / "file-to-dir").write_bytes(b"old file")
        (target / "dir-to-file").mkdir()
        (target / "dir-to-file" / "old.txt").write_bytes(b"old nested file")
        (source / "index.html").write_bytes(b"new page")
        (source / "assets" / "new.css").write_bytes(b"new asset")
        (source / "file-to-dir").mkdir()
        (source / "file-to-dir" / "new.txt").write_bytes(b"new nested file")
        (source / "dir-to-file").write_bytes(b"new file")
        return source, target

    def test_cname_presence_matrix_and_repeated_replacement(self) -> None:
        content = b"Example.invalid\r\n"
        for existing, generated in ((None, None), (content, None), (None, content), (content, content), (b"", None), (b"", b"")):
            with self.subTest(existing=existing, generated=generated), tempfile.TemporaryDirectory() as tmp:
                source, target = self.make_trees(Path(tmp))
                if existing is not None:
                    (target / "CNAME").write_bytes(existing)
                    (target / "CNAME").chmod(0o640)
                if generated is not None:
                    (source / "CNAME").write_bytes(generated)
                original = snapshot(target)
                source_before = snapshot(source)
                git_before = snapshot(target / ".git")
                expected = generated if generated is not None else existing

                for iteration in range(2):
                    page = f"page {iteration}".encode()
                    (source / "index.html").write_bytes(page)
                    self.replace_tree(source, target)
                    self.assertEqual(snapshot(target / ".git"), git_before)
                    self.assertEqual((target / "index.html").read_bytes(), page)
                    self.assertEqual((target / "assets" / "new.css").read_bytes(), b"new asset")
                    self.assertEqual((target / "file-to-dir" / "new.txt").read_bytes(), b"new nested file")
                    self.assertEqual((target / "dir-to-file").read_bytes(), b"new file")
                    for stale in ("stale.txt", "assets/stale.css", "old-directory"):
                        self.assertFalse((target / stale).exists(), stale)
                    if expected is None:
                        self.assertFalse((target / "CNAME").exists())
                    else:
                        self.assertEqual((target / "CNAME").read_bytes(), expected)
                    if existing is not None and generated is None:
                        self.assertEqual(snapshot(target)["CNAME"], original["CNAME"])
                # Only the test's deliberate index.html edits changed the source.
                source_after = snapshot(source)
                source_before.pop("index.html")
                source_after.pop("index.html")
                self.assertEqual(source_after, source_before)

    def test_conflict_leaves_entire_destination_unchanged(self) -> None:
        for generated in (b"other.invalid\n", b"EXAMPLE.invalid\n", b"example.invalid\r\n", b"example.invalid", b"", b"\xff\n"):
            with self.subTest(generated=generated), tempfile.TemporaryDirectory() as tmp:
                source, target = self.make_trees(Path(tmp))
                (target / "CNAME").write_bytes(b"example.invalid\n")
                (source / "CNAME").write_bytes(generated)
                before = snapshot(target)
                source_before = snapshot(source)
                for _ in range(2):
                    with self.assertRaisesRegex(RuntimeError, "CNAME conflict"):
                        self.replace_tree(source, target)
                    self.assertEqual(snapshot(target), before)
                    self.assertEqual(snapshot(source), source_before)

    def test_git_file_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source, target = self.make_trees(Path(tmp))
            (target / ".git" / "config").unlink()
            (target / ".git").rmdir()
            (target / ".git").write_bytes(b"gitdir: /unused/worktree\n")
            before = snapshot(target)[".git"]
            self.replace_tree(source, target)
            self.assertEqual(snapshot(target)[".git"], before)


if __name__ == "__main__":
    unittest.main()
