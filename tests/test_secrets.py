"""Only synthetic fixtures. Build the trigger strings inside the test process."""

import unittest

from flex_guardian.checks.secrets import sensitive
from tests import ids, inspect

SAMPLE = "orchid-42-local-fixture"


class SecretRules(unittest.TestCase):
    def test_sensitive_names(self):
        for key in (
            "BOT_TOKEN",
            "db_password",
            "apiKey",
            "clientSecret",
            "PRIVATE_KEY",
            "app-secret",
            "authToken",
        ):
            with self.subTest(key=key):
                self.assertTrue(sensitive(key))
        for key in ("public_key", "token_count", "passwords_allowed", "tokenizer", "key_name"):
            self.assertFalse(sensitive(key))

    def test_assignment_variations(self):
        for name, template in [
            (".env", "export BOT_TOKEN="),
            (".env.local", "DB_PASSWORD = "),
            ("config.yml", "api-key: "),
            ("project.ini", "secret = "),
        ]:
            with self.subTest(path=name):
                self.assertIn("SEC001", ids(name, template + SAMPLE))

    def test_python_json_and_javascript(self):
        for path, value in (
            ("app.py", "token = " + repr(SAMPLE)),
            ("secrets.json", '{"apiKey": "' + SAMPLE + '"}'),
            ("app.js", "const clientSecret = " + repr(SAMPLE)),
        ):
            self.assertEqual(ids(path, value), ["SEC001"])

    def test_skips_placeholders_and_dynamic_lookups(self):
        for value in (
            "",
            "$VALUE",
            "your_API_KEY",
            "changeme",
            "****",
            "None",
            "<token>",
            "example",
            "REDACTED",
        ):
            self.assertEqual(ids(".env.example", "SECRET=" + value), [], value)
        self.assertEqual(ids("app.py", "token = os.getenv('TOKEN')\npassword = get_password()"), [])
        self.assertEqual(ids("ci.yml", "api_key: " + "$" + "{{ secrets.API_KEY }}"), [])

    def test_key_header(self):
        for label in ("RSA ", "OPENSSH ", "EC ", "ENCRYPTED ", ""):
            header = "-----BEGIN " + label + "PRIVATE KEY-----"
            self.assertEqual(ids("file.pem", header), ["SEC002"])

    def test_authenticated_url(self):
        url = "postgresql://user:" + SAMPLE + "@db.invalid/name"
        self.assertEqual(ids("db.conf", url), ["SEC003"])
        self.assertFalse(ids("db.conf", "https://example.invalid"))
        self.assertFalse(ids("db.conf", "https://user:" + "$" + "PASS@db.invalid/"))

    def test_service_tokens_and_no_double_counting(self):
        for prefix in ("sk-", "ghp_", "1000000:", "github_pat_"):
            token = prefix + "a" * 42
            self.assertEqual(ids(".env.example", "TOKEN=" + token), ["SEC004"])

    def test_report_representation_contains_no_source(self):
        report = inspect(".env", "TOKEN=" + SAMPLE)
        self.assertNotIn(SAMPLE, repr(report))
        self.assertNotIn("identity=", repr(report.findings[0]))

    def test_structured_python(self):
        for prefix in ("cfg.password = ", "cfg['api_key'] = ", "client_secret: str = "):
            self.assertEqual(ids("module.py", prefix + repr(SAMPLE)), ["SEC001"])
        for prefix, end in (("connect(password=", ")"), ("data = {'api_key': ", "}")):
            self.assertEqual(ids("module.py", prefix + repr(SAMPLE) + end), ["SEC001"])
        self.assertFalse(ids("sample.py", 'print("API_KEY=", bool(value))'))

    def test_adjacent_python_literals(self):
        suffix = "a" * 42
        line = "token = " + repr("sk-") + " " + repr(suffix)
        self.assertEqual(ids("sample.py", line), ["SEC001"])
        self.assertEqual(ids("sample.py", "token = " + repr("sk-" + suffix)), ["SEC004"])

    def test_empty_document(self):
        self.assertEqual(ids("empty", ""), [])
