import io
import json
import runpy
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from flex_guardian import __version__
from flex_guardian.cli import main
from flex_guardian.demo import demo
from tests import FolderCase, command


class CommandLine(FolderCase):
    def test_no_command_and_invalid_lang(self):
        for argv in [
            [],
            ["scan", "--lang", "xx"],
            ["--lang=tr", "other"],
            ["scan", "--max-files", "text"],
        ]:
            code, stdout, stderr = command(*argv)
            self.assertEqual((code, stdout), (2, ""))
            self.assertIn("--help", stderr)

    def test_global_locale(self):
        code, stdout, err = command("--lang", "tr", "scan", str(self.root))
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Depo taraması", stdout)

    def test_bilingual_catalog(self):
        for lang, phrase in (("en", "Check catalog"), ("tr", "Kural listesi")):
            code, stdout, err = command("rules", "--lang", lang)
            self.assertEqual((code, err), (0, ""))
            self.assertIn(phrase, stdout)
            self.assertIn("SEC001", stdout)
            self.assertIn("CTR003", stdout)

    def test_invalid_root(self):
        code, out, err = command("scan", str(self.root / "missing"), "--lang=tr")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("klasör", err)

    def test_cli_does_not_echo_unknown_arguments(self):
        code, out, err = command("scan", "--unexpected", "sensitive-fixture")
        self.assertEqual(code, 2)
        self.assertNotIn("sensitive-fixture", out + err)

    def test_scan_with_exit_and_report(self):
        self.put("x.py", "print(token)")
        code, out, err = command("scan", str(self.root), "-f", "json")
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(json.loads(out)["exit_code"], 1)
        code, out, err = command("scan", str(self.root), "--fail-on", "never")
        self.assertEqual(code, 0)
        self.assertIn("PY001", out)

    def test_new_output_and_no_overwrite(self):
        target = self.root / "report.html"
        argv = ["demo", "--lang", "tr", "-f", "html", "-o", str(target)]
        self.assertEqual(command(*argv), (0, "", ""))
        original = target.read_text(encoding="utf-8")
        self.assertIn("Örnek tarama", original)
        code, _, err = command(*argv)
        self.assertEqual(code, 2)
        self.assertIn("zaten var", err)
        self.assertEqual(original, target.read_text(encoding="utf-8"))

    def test_output_path_invalid(self):
        code, _, err = command("rules", "-o", str(self.root / "missing" / "out"))
        self.assertEqual(code, 2)
        self.assertIn("Could not create", err)

    def test_review_with_output(self):
        base = self.put("base/bot.py", "")
        head = self.put("head/bot.py", "print(token)")
        output = self.root / "summary.md"
        code, out, err = command(
            "review", str(base.parent), str(head.parent), "-f", "markdown", "-o", str(output)
        )
        self.assertEqual((code, out, err), (1, "", ""))
        self.assertIn("PY001", output.read_text(encoding="utf-8"))

    def test_explicit_config_and_overrides(self):
        policy = self.put("settings.toml", '[guardian]\nfail_on="medium"\n')
        self.put("Dockerfile", "FROM app")
        args = ["scan", str(self.root), "--config", str(policy)]
        self.assertEqual(command(*args)[0], 1)
        self.assertEqual(command(*args, "--fail-on", "high")[0], 0)
        self.assertEqual(command(*args, "--exclude", "Dockerfile")[0], 0)

    def test_unsupported_limit(self):
        self.assertEqual(command("scan", str(self.root), "--max-kib", "-1")[0], 2)

    def test_write_io_failure(self):
        for error in (BrokenPipeError, OSError):
            with patch("flex_guardian.cli._write", side_effect=error):
                self.assertEqual(command("demo")[0], 2)

    def test_module_entry_version(self):
        output = io.StringIO()
        with (
            patch.object(sys, "argv", ["flex-guardian", "--version"]),
            redirect_stdout(output),
            self.assertRaises(SystemExit) as exit_,
        ):
            runpy.run_module("flex_guardian", run_name="__main__")
        self.assertEqual(exit_.exception.code, 0)
        self.assertIn(__version__, output.getvalue())

    def test_help(self):
        output = io.StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit):
            main(["scan", "--lang", "tr", "--help"])
        self.assertIn("Yerel klasörü tara", output.getvalue())


class Demo(unittest.TestCase):
    def test_documented_scenarios(self):
        report = demo()
        self.assertEqual(report.mode, "demo")
        self.assertEqual(report.scanned, 5)
        self.assertEqual(report.status(), 0)
        self.assertEqual(report.counts(), {"high": 1, "medium": 4, "low": 1})
        self.assertEqual(
            {item.rule.id for item in report.findings},
            {"CI001", "CI003", "CTR001", "ENV001", "PY001", "DEP001"},
        )

    def test_strict_mode(self):
        code, out, err = command("demo", "--lang", "tr", "--fail-on", "high", "-f", "json")
        self.assertEqual(code, 1)
        self.assertFalse(err)
        self.assertEqual(json.loads(out)["fail_on"], "high")

    def test_no_network_and_no_tree_walk(self):
        with (
            patch("socket.socket", side_effect=AssertionError),
            patch("os.scandir", side_effect=AssertionError),
        ):
            self.assertEqual(demo().scanned, 5)
