"""Public formatting interface. All formats use explicit safe fields."""

from ..model import Language, Report
from . import html, json_report, markdown, sarif, text

FORMATS = {
    "text": text.render,
    "json": json_report.render,
    "markdown": markdown.render,
    "sarif": sarif.render,
    "html": html.render,
}


def render(report: Report, fmt: str = "text", lang: Language = "en") -> str:
    return FORMATS[fmt](report, lang).rstrip() + "\n"
