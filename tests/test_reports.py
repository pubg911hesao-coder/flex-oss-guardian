import json
import unittest
from html.parser import HTMLParser

from flex_guardian.model import Problem, Report
from flex_guardian.reports import FORMATS, render
from flex_guardian.reports.text import DISPLAY_LIMIT
from flex_guardian.review import review
from tests import FolderCase, inspect


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)


class Reports(unittest.TestCase):
    def test_all_formats_redact_source(self):
        private = "synthetic-only-24-orange"
        report = inspect("settings.py", "password = " + repr(private))
        item = report.findings[0]
        for lang in ("tr", "en"):
            for fmt in FORMATS:
                with self.subTest(lang=lang, fmt=fmt):
                    text = render(report, fmt, lang)
                    self.assertIn("SEC001", text)
                    self.assertIn("settings.py", text)
                    self.assertNotIn(private, text)
                    self.assertNotIn(item.identity.hex(), text)
                    self.assertNotIn("password =", text)
                    self.assertTrue(text.endswith("\n"))

    def test_no_source_in_parser_error(self):
        report = inspect("package.json", "no-real-user-info")
        for fmt in FORMATS:
            text = render(report, fmt)
            self.assertNotIn("no-real-user-info", text)
            self.assertIn("package.json", text)

    def test_json_fields(self):
        report = inspect("p.py", "\nprint(token)")
        obj = json.loads(render(report, "json", "tr"))
        self.assertEqual(obj["schema_version"], 1)
        self.assertEqual(obj["files"]["scanned"], 1)
        self.assertEqual(obj["exit_code"], 1)
        self.assertEqual(obj["counts"]["high"], 1)
        self.assertEqual(obj["findings"][0]["line"], 2)
        self.assertEqual(obj["findings"][0]["severity"], "high")
        self.assertIn("günlüğe", obj["findings"][0]["title"])
        self.assertTrue(obj["complete"])

    def test_sarif(self):
        report = inspect("dir/name #1.py", "print(token)")
        run = json.loads(render(report, "sarif"))["runs"][0]
        self.assertTrue(run["invocations"][0]["executionSuccessful"])
        item = run["results"][0]
        self.assertEqual(item["level"], "error")
        self.assertEqual(item["ruleId"], "PY001")
        self.assertIn("PY001", {x["id"] for x in run["tool"]["driver"]["rules"]})
        loc = item["locations"][0]["physicalLocation"]
        self.assertEqual(loc["artifactLocation"]["uri"], "dir/name%20%231.py")
        self.assertEqual(loc["region"], {"startLine": 1})

    def test_sarif_problem(self):
        report = Report(problems=[Problem("src", "read", "base")])
        inv = json.loads(render(report, "sarif"))["runs"][0]["invocations"][0]
        self.assertFalse(inv["executionSuccessful"])
        self.assertIn("Base", inv["toolExecutionNotifications"][0]["message"]["text"])

    def test_unsafe_filename(self):
        path = "<script>@abc|[link](x)\n\u001b[31m.py"
        report = inspect(path, "print(token)")
        self.assertNotIn("\u001b", render(report))
        markdown = render(report, "markdown")
        self.assertNotIn("<script>", markdown)
        self.assertNotIn("[link]", markdown)
        self.assertNotIn("@abc", markdown)
        self.assertIn("&#124;", markdown)
        page = render(report, "html")
        parser = Tags()
        parser.feed(page)
        self.assertIn("article", parser.tags)
        self.assertNotIn("script", parser.tags)
        self.assertIn("&lt;script&gt;", page)

    def test_clean_and_incomplete(self):
        report = Report()
        for fmt in ("text", "html", "markdown"):
            self.assertIn("No findings", render(report, fmt))
        report.problems.append(Problem("app", "read"))
        for fmt in ("text", "html", "markdown"):
            self.assertIn("Incomplete scan", render(report, fmt))

    def test_large_report(self):
        report = inspect("p.py", "print(token)\n" * (DISPLAY_LIMIT + 1))
        for fmt in ("text", "html", "markdown"):
            self.assertIn("More results", render(report, fmt))
        self.assertEqual(len(json.loads(render(report, "json"))["findings"]), DISPLAY_LIMIT + 1)

    def test_deterministic_across_runs(self):
        first, second = [inspect("bot.py", "print(token)") for _ in range(2)]
        for fmt in FORMATS:
            self.assertEqual(render(first, fmt), render(second, fmt))


class ReviewReports(FolderCase):
    def test_summary(self):
        base = self.put("old/a.py", "print(token)")
        head = self.put("new/a.py", "print(token)")
        report = review(base.parent, head.parent)
        for fmt in ("text", "html", "markdown"):
            self.assertIn("Existing findings", render(report, fmt))
            self.assertIn("No new findings", render(report, fmt))
        comparison = json.loads(render(report, "json"))["comparison"]
        self.assertEqual(comparison, {"baseline_scanned": 1, "changed": 0, "existing": 1, "removed": 0})
