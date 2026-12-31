import unittest

from tests import ids, inspect


class PythonChecks(unittest.TestCase):
    def test_logging(self):
        for call in (
            "print(token)",
            "logging.info('output', api_key)",
            "self.logger.warning(cfg.password)",
            "log.error(f'result {bot_token!r}')",
            "print(settings['DB_PASSWORD'])",
        ):
            with self.subTest(call=call):
                self.assertEqual(ids("app.py", call), ["PY001"])

    def test_wrapped_and_nonsensitive_values(self):
        for call in (
            "print(bool(token))",
            "print('token')",
            "logging.debug(public_key)",
            "thing.info(token)",
            "do_it()(token)",
        ):
            self.assertEqual(ids("main.py", call), [])

    def test_annotation_only(self):
        self.assertFalse(ids("module.py", "password: str"))

    def test_debug(self):
        for call in ("app.run(debug=True)", "FastAPI(debug=True)", "Starlette(debug=True)"):
            self.assertEqual(ids("web.py", call), ["PY002"])
        for call in ("app.run(debug=False)", "app.run(debug=local)", "other.run(debug=True)"):
            self.assertFalse(ids("web.py", call))

    def test_syntax_issue_keeps_text_findings(self):
        report = inspect("a.py", "print(\n" + "SECRET = " + repr("invalid-syntax-fixture"))
        self.assertEqual(report.status(), 2)
        self.assertEqual(report.findings[0].rule.id, "SEC001")
        self.assertEqual(report.problems[0].reason, "syntax")

    def test_non_python_files(self):
        self.assertFalse(ids("readme.md", "print(token)"))
