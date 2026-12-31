import os
from pathlib import Path
from unittest import mock

from flex_guardian.engine import scan
from flex_guardian.model import GuardianError
from flex_guardian.paths import display
from tests import FolderCase


class FileHandling(FolderCase):
    def test_hidden_ignored_and_binary(self):
        self.put("empty")
        self.put("data.bin", b"\0\1")
        self.put("venv/main.py", "print(token)")
        self.put(".git/config")
        self.put(".hidden/notes.txt")
        self.put("build/output.txt")
        self.put("pkg.egg-info/file")
        report = self.check_tree()
        self.assertEqual((report.scanned, report.ignored, report.binary), (2, 4, 1))
        self.assertEqual(report.status(), 0)

    def test_bom_encodings(self):
        for encoding in ("utf-8-sig", "utf-16"):
            self.put("a.py", "print(token)".encode(encoding))
            self.assertEqual(self.check_tree().status(), 1)

    def test_bad_encoding(self):
        self.put("text", b"\x93text")
        self.assertEqual(self.check_tree().problems[0].reason, "encoding")

    def test_too_large(self):
        self.put("large", b"." * 1025)
        self.assertEqual(self.check_tree(max_kib=1).problems[0].reason, "size")

    def test_size_checked_again_after_open(self):
        self.put("file", "small")
        with mock.patch("flex_guardian.files._read", return_value=b"a" * 1025):
            self.assertEqual(self.check_tree(max_kib=1).status(), 2)

    def test_line_limits(self):
        self.put("wide", "a" * 32769)
        self.put("long", "\n" * 100001)
        self.assertEqual([p.reason for p in self.check_tree().problems], ["line_limit"] * 2)

    def test_limits(self):
        self.put("first", "text")
        self.put("dir/second", "text")
        self.assertEqual(self.check_tree(max_files=1).problems[0].reason, "file_limit")
        for key, reason in (
            ("MAX_DEPTH", "depth"),
            ("MAX_TREE_BYTES", "volume"),
            ("MAX_ENTRIES", "entry_limit"),
        ):
            with mock.patch("flex_guardian.files." + key, 0):
                self.assertEqual(self.check_tree().problems[0].reason, reason)

    def test_exclusions(self):
        self.put("lib/alpha.py", "print(token)")
        self.put("docs/a.txt")
        self.put("src/a.txt")
        report = self.check_tree(exclude=("lib/", "docs/*"))
        self.assertEqual((report.scanned, report.ignored), (1, 2))

    def test_errors_are_not_silent(self):
        self.put("example")
        for operation in ("_read", "os.scandir"):
            with mock.patch("flex_guardian.files." + operation, side_effect=PermissionError):
                report = self.check_tree()
                self.assertEqual(report.status(), 2)
                self.assertEqual(report.problems[0].reason, "read")

    def test_missing_and_file_roots(self):
        for path in (self.root / "missing", self.put("regular.txt")):
            with self.assertRaises(GuardianError):
                scan(path)

    def test_links_are_skipped(self):
        target = self.put("dir/file", "text")
        try:
            (self.root / "file_link").symlink_to(target)
            (self.root / "dir_link").symlink_to(target.parent, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation not available")
        result = self.check_tree()
        self.assertEqual((result.scanned, result.links), (1, 2))
        with self.assertRaises(GuardianError):
            scan(self.root / "dir_link")

    @mock.patch("flex_guardian.files.os.fstat")
    def test_type_changed_on_open(self, fstat):
        self.put("regular")
        fstat.return_value = mock.Mock(st_mode=0)
        self.assertEqual(self.check_tree().status(), 2)

    def test_display_escapes_controls(self):
        self.assertEqual(display("ç\nx\u202e"), "ç\\u000ax\\u202e")

    def test_nonregular_entries(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO not available")
        os.mkfifo(Path(self.root, "pipe"))
        self.assertEqual(self.check_tree().ignored, 1)
