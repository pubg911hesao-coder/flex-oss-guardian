"""Markdown for GitHub job summaries. Never interpolate unchecked Markdown syntax."""

from html import escape

from ..i18n import t, verdict
from ..model import Language, Report
from ..paths import display
from .text import DISPLAY_LIMIT, metrics, problem_label


def _cell(value: str) -> str:
    # Entity-encode punctuation that can break out of an inline code cell or
    # trigger mentions/autolinks in a rendered pull request summary.
    special = set("\\|[]*!_~#@" + chr(96))
    text = "".join(f"&#{ord(char)};" if char in special else escape(char) for char in value)
    return "<code>" + text + "</code>"


def render(report: Report, lang: Language) -> str:
    lines = [
        f"## FLEX OSS Guardian · {t(lang, report.mode)}",
        "",
        f"**{verdict(report, lang)}** · {t(lang, 'threshold')} — {t(lang, report.threshold)}",
        "",
        " · ".join(f"**{n}** {t(lang, level)}" for level, n in report.counts().items()),
        "",
        " · ".join(f"{label} {n}" for label, n in metrics(report, lang)),
        "",
    ]
    if report.findings:
        columns = ("severity", "rule", "location", "finding", "action")
        lines.append("| " + " | ".join(t(lang, col) for col in columns) + " |")
        lines.append("|" + " --- |" * len(columns))
        for item in report.findings[:DISPLAY_LIMIT]:
            title, fix = item.rule.describe(lang)
            loc = _cell(f"{display(item.path)}:{item.line}")
            lines.append(f"| {t(lang, item.rule.level)} | {item.rule.id} | {loc} | {title} | {fix} |")
    else:
        lines.append(t(lang, "none_new" if report.mode == "review" else "clean"))
    if report.problems:
        lines += ["", f"### {t(lang, 'partial')}", "", t(lang, "notice"), ""]
        lines.extend("- " + _cell(problem_label(p, lang)) for p in report.problems[:DISPLAY_LIMIT])
    if max(len(report.problems), len(report.findings)) > DISPLAY_LIMIT:
        lines += ["", t(lang, "limited")]
    return "\n".join(lines)
