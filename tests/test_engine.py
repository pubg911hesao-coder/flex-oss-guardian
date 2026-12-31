from unittest import mock

from flex_guardian.catalog import BY_ID, RULES
from flex_guardian.model import LEVELS, Document
from tests import FolderCase


class Engine(FolderCase):
    def test_catalog_integrity(self):
        self.assertEqual(len(RULES), len(BY_ID))
        for rule in RULES:
            self.assertIn(rule.level, LEVELS)
            self.assertRegex(rule.id, r"^[A-Z]{2,3}\d{3}$")
            self.assertNotEqual(rule.en, rule.tr)
            self.assertTrue(all(rule.en + rule.tr))

    def test_severity(self):
        self.put("requirements.txt", "plugin>=1")
        for threshold, expected in (("high", 0), ("medium", 1), ("low", 1), ("never", 0)):
            self.assertEqual(self.check_tree(fail_on=threshold).status(), expected)
        self.assertEqual(self.check_tree().counts(), {"high": 0, "medium": 1, "low": 0})

    def test_rule_disabled(self):
        self.put("bot.py", "print(token)")
        self.assertFalse(self.check_tree(disable=("PY001",)).findings)

    def test_incomplete_beats_finding(self):
        self.put("bot.py", "print(token)")
        self.put("package.json", "{")
        self.assertEqual(self.check_tree().status(), 2)

    def test_deduplication(self):
        self.put("bot.py", "print(token); print(token)")
        self.assertEqual(len(self.check_tree().findings), 1)

    def test_unique_order(self):
        for name in ("z.py", "A/b.py", "test.py"):
            self.put(name, "print(token)\nprint(password)")
        report = self.check_tree()
        pairs = [(x.path, x.line) for x in report.findings]
        self.assertEqual(pairs, sorted(set(pairs)))
        self.assertEqual(len(pairs), 6)

    @mock.patch("flex_guardian.engine.MAX_FINDINGS", 1)
    def test_limit(self):
        self.put("bot.py", "print(token)\nprint(password)")
        report = self.check_tree()
        self.assertEqual(len(report.findings), 1)
        self.assertEqual(report.problems[0].reason, "finding_limit")
        self.assertEqual(report.status(), 2)

    def test_content_not_in_repr(self):
        doc = Document("file", "private-fixture")
        self.assertNotIn("private-fixture", repr(doc))

    def test_scan_never_executes_the_input(self):
        sentinel = self.root / "ran"
        self.put("evil.py", "from pathlib import Path\nPath(" + repr(str(sentinel)) + ").touch()")
        self.put("sitecustomize.py", "raise RuntimeError()")
        self.assertEqual(self.check_tree().status(), 0)
        self.assertFalse(sentinel.exists())
