"""Keep release metadata and documented workflows aligned."""

import re
import tomllib
import unittest
from pathlib import Path

from flex_guardian import __version__
from flex_guardian.config import load_policy
from flex_guardian.engine import scan

ROOT = Path(__file__).resolve().parent.parent


class RepositoryContract(unittest.TestCase):
    def test_version_and_entry_point(self):
        metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        self.assertEqual(metadata["version"], __version__)
        self.assertEqual(metadata["dependencies"], [])
        self.assertEqual(metadata["scripts"]["flex-guardian"], "flex_guardian.cli:main")
        self.assertEqual(metadata["license"], "MIT")

    def test_sample_policy(self):
        path = ROOT / "guardian.example.toml"
        if not path.exists():
            self.skipTest("Source distribution without repository examples")
        self.assertEqual(load_policy(path).disable, ())

    def test_workflow_pins_and_permissions(self):
        folder = ROOT / ".github" / "workflows"
        if not folder.exists():
            self.skipTest("Repository workflows unavailable")
        for path in folder.glob("*.yml"):
            text = path.read_text(encoding="utf-8")
            self.assertIn("contents: read", text)
            self.assertNotIn("pull_request_target", text)
            for ref in re.findall(r"uses:\s*(\S+)", text):
                self.assertRegex(ref, r"^actions/[^@]+@[a-f0-9]{40}$")
            self.assertEqual(
                text.count("uses: actions/checkout@"), text.count("persist-credentials: false")
            )

    def test_source_passes_its_own_checks(self):
        result = scan(ROOT / "flex_guardian")
        self.assertGreater(result.scanned, 0)
        self.assertEqual(result.problems, [])
        self.assertEqual(result.findings, [])
