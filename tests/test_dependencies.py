import unittest

from tests import ids, inspect


class Dependencies(unittest.TestCase):
    def test_application_pins(self):
        content = "uvicorn[standard]==0.30.0\nflask == 3.0.2 ; python_version >= '3.11'\nanyio===4.5\n"
        self.assertEqual(ids("requirements-prod.txt", content), [])

    def test_ranges(self):
        for pattern in ("a", "abc>=1", "abc~=2.0", "demo[http]>=2.0", "alpha==2.*", "foo != 5"):
            self.assertEqual(ids("requirements.in", pattern), ["DEP001"])

    def test_config_location(self):
        self.assertEqual(ids("dir/requirements/base.txt", "tool"), ["DEP001"])
        self.assertEqual(ids("constraints.txt", "tool"), ["DEP001"])
        self.assertFalse(ids("notes.txt", "tool"))

    def test_comments_options_and_local_refs(self):
        content = (
            "\n# header\n--require-hashes\n-r other.txt\n./local\nthing==1.0 \\\n  --hash=sha256:abc\n"
        )
        self.assertEqual(ids("requirements.txt", content), [])

    def test_insecure_sources(self):
        content = "--index-url http://index.invalid/simple\n--trusted-host index.invalid\nsample @ http://files.invalid/a.whl"
        report = inspect("requirements.txt", content)
        self.assertEqual(
            [(x.rule.id, x.line) for x in report.findings], [("DEP002", 1), ("DEP003", 2), ("DEP002", 3)]
        )

    def test_git_reference_and_editable(self):
        url = "git+https://git.invalid/org/p@"
        for prefix in ("", "-e ", "tool @ ", "tool@", "tool[dev] @ "):
            self.assertEqual(ids("requirements.txt", prefix + url + "main"), ["DEP004"])
            self.assertEqual(ids("requirements.txt", prefix + url + "a" * 40), [])

    def test_safe_index(self):
        self.assertEqual(ids("requirements.txt", "--index-url https://index.invalid/simple"), [])
