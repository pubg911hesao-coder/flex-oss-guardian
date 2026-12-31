from flex_guardian.config import Policy
from flex_guardian.review import review
from tests import FolderCase


class Comparison(FolderCase):
    def setUp(self):
        super().setUp()
        self.base, self.head = self.root / "base", self.root / "head"
        self.base.mkdir()
        self.head.mkdir()

    def compare(self, **settings):
        return review(self.base, self.head, Policy(**settings))

    def test_shifted_lines(self):
        self.put("base/app.py", "print(token)")
        self.put("head/app.py", "# comment\n\nprint(token)\n")
        report = self.compare()
        self.assertEqual(report.existing, 1)
        self.assertEqual(report.changed, 1)
        self.assertEqual(report.status(), 0)
        self.assertFalse(report.findings)

    def test_duplicate_is_new(self):
        self.put("base/app.py", "print(token)")
        self.put("head/app.py", "print(token)\nprint(token)\n")
        report = self.compare()
        self.assertEqual(report.status(), 1)
        self.assertEqual(report.existing, 1)
        self.assertEqual([f.line for f in report.findings], [2])

    def test_changed_assignment_at_same_location(self):
        for prefix in ("base", "head"):
            self.put(prefix + "/config.py", "api_key = " + repr("invented-value-" + prefix))
        report = self.compare()
        self.assertEqual((report.existing, report.removed), (0, 1))
        self.assertEqual(len(report.findings), 1)

    def test_deletion_and_insertion(self):
        self.put("base/old.py", "print(token)")
        self.put("head/new.py", "app.run(debug=True)")
        report = self.compare()
        self.assertEqual((report.changed, report.removed, report.existing), (2, 1, 0))
        self.assertEqual(report.status(), 0)
        self.assertEqual(self.compare(fail_on="medium").status(), 1)

    def test_moved_path(self):
        self.put("base/a.py", "print(token)")
        self.put("head/b.py", "print(token)")
        report = self.compare()
        self.assertEqual(report.removed, 1)
        self.assertEqual(report.findings[0].path, "b.py")

    def test_incomplete_base_and_head(self):
        self.put("base/invalid.py", "a(")
        self.put("head/broken.py", "b(")
        report = self.compare()
        self.assertEqual(report.status(), 2)
        self.assertEqual([p.side for p in report.problems], ["base", "head"])

    def test_missing_template_entry_in_unchanged_source(self):
        for version in ("base", "head"):
            self.put(version + "/app.py", "os.getenv('SERVICE_PORT')")
        self.put("base/.env.example", "SERVICE_PORT=")
        self.put("head/.env.example", "")
        report = self.compare()
        self.assertEqual(report.changed, 1)
        self.assertEqual(report.findings[0].rule.id, "ENV001")

    def test_new_manifest_order_is_not_a_new_finding(self):
        self.put("base/package.json", '{"dependencies":{"one":"*","two":"^2"}}')
        self.put("head/package.json", '{"dependencies":{"two":"^2","one":"*"}}')
        self.assertFalse(self.compare().findings)

    def test_identical_and_empty(self):
        report = self.compare()
        self.assertEqual(report.changed, 0)
        self.assertEqual(report.baseline_scanned, 0)
        self.assertFalse(report.findings)
