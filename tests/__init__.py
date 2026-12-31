"""Fixtures for hermetic tests with no external dependencies."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from flex_guardian.cli import main
from flex_guardian.config import Policy
from flex_guardian.engine import inspect_documents, scan
from flex_guardian.model import Document, Report


def inspect(path: str, content: str) -> Report:
    stream = [Document(path, content)]
    return inspect_documents(stream, Policy(), Report(), b"tests").report


def ids(path: str, content: str) -> list[str]:
    return [x.rule.id for x in inspect(path, content).findings]


def command(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class FolderCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def put(self, name: str, text: str | bytes = "") -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            path.write_bytes(text)
        else:
            path.write_text(text, encoding="utf-8")
        return path

    def check_tree(self, **settings):
        return scan(self.root, Policy(**settings))
