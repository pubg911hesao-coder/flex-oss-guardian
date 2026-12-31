import json
import unittest

from tests import ids, inspect


class JavaScriptChecks(unittest.TestCase):
    def test_sections_and_floating_versions(self):
        for section in ("dependencies", "optionalDependencies", "devDependencies"):
            source = json.dumps({section: {"alpha": "*", "beta": "latest", "gamma": "^2.0"}})
            self.assertEqual(ids("package.json", source), ["JS001", "JS001"])

    def test_normal_and_private(self):
        self.assertEqual(ids("package.json", '{"name":"sample-internal"}'), ["JS002"])
        self.assertFalse(ids("package.json", '{"name":"sample-internal","private":true}'))
        self.assertFalse(ids("package.json", '{"name":"public-demo"}'))

    def test_reports_correct_line(self):
        source = json.dumps({"dependencies": {"alpha": "latest"}}, indent=2)
        self.assertEqual(inspect("package.json", source).findings[0].line, 3)

    def test_non_registry_source(self):
        source = json.dumps(
            {"dependencies": {"beta": "http://package.invalid", "alpha": "github:org/repo"}}
        )
        self.assertEqual(ids("package.json", source), ["DEP002", "DEP004"])

    def test_bad_manifest_never_claims_success(self):
        for source in ("{", "[1]", '{"dependencies":null}', '{"dependencies":{"foo":1}}'):
            self.assertEqual(inspect("package.json", source).status(), 2)
        self.assertEqual(inspect("package-lock.json", "{").status(), 0)
