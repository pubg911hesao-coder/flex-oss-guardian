import unittest

from tests import ids

FILE = ".github/workflows/ci.yml"


class Workflows(unittest.TestCase):
    def test_remote_action_tags(self):
        for ref in ("v4", "main", "abc123"):
            self.assertEqual(ids(FILE, "  - uses: org/action@" + ref), ["CI001"])

    def test_checkout_is_checked_separately(self):
        self.assertEqual(ids(FILE, "- uses: actions/checkout@v6\n"), ["CI001", "CI003"])
        self.assertEqual(ids(FILE, "- uses: actions/checkout@" + "a" * 40), ["CI003"])

    def test_pinned_checkout(self):
        step = (
            "- uses: 'actions/checkout@"
            + "a" * 40
            + "' # v6\n  with:\n    # setting\n    persist-credentials: 'false'\n"
        )
        self.assertFalse(ids(FILE, step))

    def test_named_step(self):
        step = (
            "- name: Get code\n  uses: actions/checkout@"
            + "a" * 40
            + "\n  with:\n    persist-credentials: false"
        )
        self.assertFalse(ids(FILE, step))

    def test_setting_from_another_step_does_not_count(self):
        steps = "- uses: actions/checkout@v6\n- uses: ./other\n  with:\n    persist-credentials: false"
        self.assertIn("CI003", ids(FILE, steps))

    def test_action_exclusions(self):
        self.assertFalse(ids(FILE, "  - uses: ./a\n  - uses: docker://alpine:3"))
        self.assertFalse(ids(".github/example.yml", "permissions: write-all"))
        self.assertFalse(ids(FILE, "# permissions: write-all\npermissions: read-all"))

    def test_broad_permissions(self):
        self.assertEqual(ids(".github/workflows/test.yaml", "permissions: write-all"), ["CI002"])
