from flex_guardian.config import Policy, load_policy
from flex_guardian.model import GuardianError
from tests import FolderCase


class Configuration(FolderCase):
    def test_defaults(self):
        policy = load_policy()
        self.assertEqual(policy.fail_on, "high")
        self.assertEqual(policy.max_kib, 1024)
        self.assertEqual(policy.disable, ())

    def test_merge(self):
        file = self.put(
            "policy.toml",
            '[guardian]\nfail_on="medium"\nexclude=["a/*"]\ndisable=["PY002"]\nmax_files=12',
        )
        policy = load_policy(file, fail_on="never", exclude=["b/*"], max_kib=None)
        self.assertEqual(policy.exclude, ("a/*", "b/*"))
        self.assertEqual(policy.fail_on, "never")
        self.assertEqual(policy.disable, ("PY002",))
        self.assertEqual(policy.max_files, 12)

    def test_rejects_unrecognized_or_invalid_config(self):
        for content in (
            "[other]",
            "[guardian]\nunknown=1",
            "[guardian]\ndisable='CI001'",
            "guardian=3",
            "not TOML!",
            b"\xff",
            "#" * 65537,
        ):
            with self.subTest(short=str(content)[:24]), self.assertRaises(GuardianError):
                load_policy(self.put("test.toml", content))

    def test_missing_policy(self):
        with self.assertRaises(GuardianError):
            load_policy(self.root / "missing.toml")

    def test_invalid_values(self):
        for kwargs in [
            {"fail_on": "all"},
            {"max_files": True},
            {"max_kib": 0},
            {"max_kib": 4097},
            {"max_files": 100001},
            {"disable": ("BAD001",)},
            {"exclude": ("",)},
            {"disable": (3,)},
            {"disable": []},
            {"max_files": 1.2},
        ]:
            with self.subTest(kwargs=kwargs), self.assertRaises(GuardianError):
                Policy(**kwargs)

    def test_no_implicit_discovery(self):
        self.put("guardian.toml", '[guardian]\ndisable=["PY001"]')
        self.put("main.py", "print(token)")
        self.assertEqual(self.check_tree().status(), 1)
