from tests import FolderCase


class EnvironmentChecks(FolderCase):
    def test_incomplete_template(self):
        self.put(".env.example", "export HOST=\n# ADMIN_ID=\n")
        self.put(
            "bot.py",
            "import os\nos.environ['HOST']\nos.environ.get('ADMIN_ID')\nos.getenv('ADMIN_ID')\nos.getenv('PORT')",
        )
        report = self.check_tree()
        self.assertEqual([(f.rule.id, f.line) for f in report.findings], [("ENV001", 3), ("ENV001", 5)])

    def test_no_implicit_obligation_to_add_template(self):
        self.put("app.py", "os.environ['PORT']")
        self.assertFalse(self.check_tree().findings)

    def test_ignores_writes_and_dynamic_keys(self):
        self.put(".env.example")
        self.put("app.py", "os.environ['VAR'] = value\nos.getenv(key)\nos.getenv('INVALID KEY')")
        self.assertFalse(self.check_tree().findings)

    def test_local_files_and_negation(self):
        for name in (".env", "bot/.env", ".env.local", ".env.sample", ".env.example"):
            self.put(name)
        self.put(".gitignore", ".env\n.env.*\n!.env.local\n!.env.example\n")
        report = self.check_tree()
        self.assertEqual([f.path for f in report.findings], [".env.local"])
        self.assertEqual(report.findings[0].rule.id, "ENV002")

    def test_root_anchor(self):
        self.put(".env")
        self.put("nested/.env")
        self.put(".gitignore", "/.env")
        self.assertEqual([f.path for f in self.check_tree().findings], ["nested/.env"])

    def test_gitignore_does_not_suppress_secret_checks(self):
        self.put(".env", "SECRET=" + "synthetic-rose-value")
        self.put(".gitignore", ".env\n")
        self.assertEqual([f.rule.id for f in self.check_tree().findings], ["SEC001"])
