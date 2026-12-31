"""SARIF 2.1.0. Do not attach source snippets or content fingerprints."""

import json
from urllib.parse import quote

from .. import __version__
from ..catalog import RULES
from ..model import Language, Report
from ..paths import display
from .text import problem_label

LEVEL_MAP = {"high": "error", "medium": "warning", "low": "note"}


def render(report: Report, lang: Language) -> str:
    rules = []
    for rule in RULES:
        title, remedy = rule.describe(lang)
        rules.append(
            {
                "id": rule.id,
                "shortDescription": {"text": title},
                "help": {"text": remedy},
                "defaultConfiguration": {"level": LEVEL_MAP[rule.level]},
            }
        )
    invocation = {"executionSuccessful": not report.problems, "exitCode": report.status()}
    if report.problems:
        invocation["toolExecutionNotifications"] = [
            {"level": "error", "message": {"text": problem_label(p, lang)}} for p in report.problems
        ]
    run = {
        "tool": {"driver": {"name": "FLEX OSS Guardian", "version": __version__, "rules": rules}},
        "language": lang,
        "invocations": [invocation],
        "results": [],
    }
    for item in report.findings:
        title, fix = item.rule.describe(lang)
        location = {
            "artifactLocation": {"uri": quote(display(item.path), safe="/")},
            "region": {"startLine": item.line},
        }
        run["results"].append(
            {
                "ruleId": item.rule.id,
                "level": LEVEL_MAP[item.rule.level],
                "message": {"text": f"{title}. {fix}"},
                "locations": [{"physicalLocation": location}],
            }
        )
    return json.dumps(
        {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [run],
        },
        ensure_ascii=False,
        indent=2,
    )
