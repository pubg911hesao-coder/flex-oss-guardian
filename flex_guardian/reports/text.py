"""The plain terminal view also provides common labels for human-readable reports."""

from collections.abc import Iterator

from ..catalog import RULES
from ..i18n import t, verdict
from ..model import Language, Problem, Report
from ..paths import display

DISPLAY_LIMIT = 300


def metrics(report: Report, lang: Language) -> Iterator[tuple[str, int]]:
    keys = ["scanned", "ignored", "binary", "links"]
    if report.mode == "review":
        keys.extend(["baseline_scanned", "changed", "existing", "removed"])
    for key in keys:
        yield t(lang, key), getattr(report, key)


def problem_label(item: Problem, lang: Language) -> str:
    prefix = t(lang, item.side) + " / " if item.side else ""
    return prefix + display(item.path) + " — " + t(lang, item.reason)


def catalog(lang: Language) -> str:
    lines = [f"FLEX OSS Guardian · {t(lang, 'rules')} ({len(RULES)})"]
    for rule in RULES:
        title, fix = rule.describe(lang)
        lines.append(f"{rule.id:<7} {t(lang, rule.level):<8} {title}\n{' ' * 17}{fix}")
    return "\n".join(lines) + "\n"


def render(report: Report, lang: Language) -> str:
    lines = [
        f"FLEX OSS Guardian · {t(lang, report.mode)} · {verdict(report, lang)}",
        "   ".join(f"{t(lang, k)} {v}" for k, v in report.counts().items()),
        "   ".join(f"{label} {n}" for label, n in metrics(report, lang)),
        f"{t(lang, 'threshold')} — {t(lang, report.threshold)}",
    ]
    if not report.findings:
        lines.extend(["", t(lang, "none_new" if report.mode == "review" else "clean")])
    for item in report.findings[:DISPLAY_LIMIT]:
        title, fix = item.rule.describe(lang)
        lines.extend(
            [
                "",
                f"[{t(lang, item.rule.level)}] {item.rule.id}  {display(item.path)}:{item.line}",
                f"  {title}",
                f"  {fix}",
            ]
        )
    if report.problems:
        lines.extend(["", t(lang, "notice")])
        lines.extend(f"! {problem_label(item, lang)}" for item in report.problems[:DISPLAY_LIMIT])
    if max(len(report.findings), len(report.problems)) > DISPLAY_LIMIT:
        lines.append(t(lang, "limited"))
    return "\n".join(lines)
