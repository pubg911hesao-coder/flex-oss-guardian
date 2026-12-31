"""Versioned, stable JSON contract for local automation."""

import json

from .. import __version__
from ..i18n import t
from ..model import Language, Report
from ..paths import display


def as_object(report: Report, lang: Language) -> dict:
    output = {
        "schema_version": 1,
        "tool": "FLEX OSS Guardian",
        "version": __version__,
        "mode": report.mode,
        "language": lang,
        "fail_on": report.threshold,
        "exit_code": report.status(),
        "complete": not report.problems,
        "counts": report.counts(),
        "files": {k: getattr(report, k) for k in ("scanned", "ignored", "binary", "links")},
        "findings": [],
        "problems": [
            {"path": display(p.path), "side": p.side, "code": p.reason, "message": t(lang, p.reason)}
            for p in report.problems
        ],
    }
    if report.mode == "review":
        output["comparison"] = {
            k: getattr(report, k) for k in ("baseline_scanned", "changed", "existing", "removed")
        }
    for item in report.findings:
        title, fix = item.rule.describe(lang)
        output["findings"].append(
            {
                "path": display(item.path),
                "line": item.line,
                "rule": item.rule.id,
                "severity": item.rule.level,
                "title": title,
                "remediation": fix,
            }
        )
    return output


def render(report: Report, lang: Language) -> str:
    return json.dumps(as_object(report, lang), ensure_ascii=False, indent=2)
