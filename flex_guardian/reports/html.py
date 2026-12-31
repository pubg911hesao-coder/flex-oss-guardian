"""Portable script-free HTML. No resources loaded from the network."""

from html import escape

from .. import __version__
from ..i18n import t, verdict
from ..model import Language, Report
from ..paths import display
from .text import DISPLAY_LIMIT, metrics, problem_label

CSS = """
*{box-sizing:border-box}
body{margin:0;color:#142d32;background:#f6f8f8;font:16px/1.55 system-ui,sans-serif}
main{max-width:940px;margin:auto;padding:32px 24px 64px}
header,aside{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{border-bottom:1px solid #cad9d9;padding-bottom:18px}
header b{font-size:18px;letter-spacing:-.5px}
em{font-style:normal;color:#007364}
h1{font-size:clamp(28px,5vw,42px);line-height:1.2;letter-spacing:-1px;margin:32px 0 10px}
aside{margin-bottom:22px;color:#456368}
small,code,.count{font:14px/1.4 ui-monospace,monospace;overflow-wrap:anywhere}
.count{font-size:30px;font-weight:700;display:block}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
section div,article{background:#fff;border:1px solid #d9e4e4;border-radius:12px;padding:18px}
section div{border-top:3px solid currentColor}
.high{color:#ab2d39}.medium{color:#965000}.low{color:#266096}
dl{display:flex;flex-wrap:wrap;gap:10px 24px;font-size:14px;color:#51676b;margin:20px 0 30px}
dl div{display:flex;gap:6px}dd{margin:0;color:#142d32;font-weight:650}
article{margin:12px 0;break-inside:avoid}
article div{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:baseline}
article b{font-size:14px}
h2{font-size:18px;line-height:1.35;margin:10px 0 4px}
p{color:#456368;margin:0;overflow-wrap:anywhere}
code{color:#344e54}
footer{margin-top:32px;border-top:1px solid #cad9d9;padding-top:15px;color:#536c70}
@media(max-width:520px){main{padding:18px 14px}section div{padding:12px;font-size:14px}article{padding:14px}code{width:100%}}
@media print{body{background:white}main{padding:0}}
"""


def render(report: Report, lang: Language) -> str:
    title = t(lang, report.mode)
    parts = [
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">""",
        f"<title>{title} · FLEX OSS Guardian</title><style>{CSS}</style></head>",
        f"<body><main><header><b><em>FLEX</em> OSS Guardian</b><small>v{__version__}</small></header>",
        f"<h1>{title}</h1><aside><strong>{verdict(report, lang)}</strong>",
        f"<span>{t(lang, 'threshold')} — {t(lang, report.threshold)}</span></aside>",
        "<section>",
    ]
    for level, n in report.counts().items():
        parts.append(f'<div class="{level}"><span class="count">{n}</span>{t(lang, level)}</div>')
    parts.append("</section><dl>")
    parts.extend(f"<div><dt>{label}</dt><dd>{n}</dd></div>" for label, n in metrics(report, lang))
    parts.append("</dl>")
    if report.problems:
        parts.append(f"<article><h2>{t(lang, 'partial')}</h2><p>{t(lang, 'notice')}</p>")
        for problem in report.problems[:DISPLAY_LIMIT]:
            parts.append(f"<p><code>{escape(problem_label(problem, lang))}</code></p>")
        parts.append("</article>")
    if not report.findings:
        parts.append("<p>" + t(lang, "none_new" if report.mode == "review" else "clean") + "</p>")
    for item in report.findings[:DISPLAY_LIMIT]:
        title, remedy = item.rule.describe(lang)
        parts.extend(
            [
                f'<article><div><b class="{item.rule.level}">{t(lang, item.rule.level)} · {item.rule.id}</b>',
                f"<code>{escape(display(item.path))}:{item.line}</code></div>",
                f"<h2>{escape(title)}</h2><p>{escape(remedy)}</p></article>",
            ]
        )
    if max(len(report.findings), len(report.problems)) > DISPLAY_LIMIT:
        parts.append(f"<p>{t(lang, 'limited')}</p>")
    parts.append("</main></body></html>")
    return "\n".join(parts)
