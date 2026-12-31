"""FLEX OSS Guardian command-line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .config import load_policy
from .demo import demo
from .engine import scan
from .i18n import t
from .model import THRESHOLDS, GuardianError, Language
from .reports import FORMATS, render
from .reports.text import catalog
from .review import review


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        # argparse's default diagnostic can echo sensitive arguments.
        raise GuardianError("invalid_args")


def parser(lang: Language) -> Parser:
    def label(en: str, tr: str) -> str:
        return tr if lang == "tr" else en

    app = Parser(
        prog="flex-guardian",
        description=label("Review a local source tree offline.", "Yerel bir projeyi çevrimdışı incele."),
        epilog=label(
            "Example: flex-guardian demo --format html -o demo.html",
            "Örnek: flex-guardian demo --lang tr --format html -o ornek.html",
        ),
        allow_abbrev=False,
    )
    app.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    app.add_argument("--lang", choices=("en", "tr"), default="en", help=label("Language", "Dil"))
    commands = app.add_subparsers(required=True, dest="command", metavar="{scan,review,demo,rules}")
    for name, explanation in (
        ("scan", label("Check a local folder", "Yerel klasörü tara")),
        (
            "review",
            label(
                "Show new findings between two folders", "İki klasör arasındaki yeni bulguları göster"
            ),
        ),
        ("demo", label("Try five in-memory samples", "Bellekteki beş örnek dosyayı dene")),
        ("rules", label("List available rules and fixes", "Kuralları ve çözüm önerilerini listele")),
    ):
        sub = commands.add_parser(name, help=explanation, description=explanation, allow_abbrev=False)
        sub.add_argument(
            "--lang", choices=("en", "tr"), default=argparse.SUPPRESS, help=label("Language", "Dil")
        )
        sub.add_argument(
            "-o", "--output", type=Path, help=label("Save to a new file", "Yeni bir dosyaya yaz")
        )
        if name == "rules":
            continue
        sub.add_argument(
            "-f",
            "--format",
            choices=tuple(FORMATS),
            default="text",
            help=label("Report format", "Rapor biçimi"),
        )
        sub.add_argument(
            "--fail-on",
            choices=THRESHOLDS,
            help=label("Minimum severity for exit 1", "Çıkış kodu 1 için en düşük önem düzeyi"),
        )
        if name == "demo":
            continue
        sub.add_argument(
            "--config", type=Path, help=label("Trusted TOML policy", "Güvenilir TOML ayar dosyası")
        )
        sub.add_argument(
            "--exclude",
            action="append",
            metavar="GLOB",
            help=label("Skip a path pattern. Repeatable.", "Dışlanacak yol kalıbı. Tekrarlanabilir."),
        )
        sub.add_argument(
            "--max-kib", type=int, help=label("Per-file size limit in KiB", "Dosya başına KiB sınırı")
        )
        sub.add_argument("--max-files", type=int, help=label("File count limit", "Dosya sayısı sınırı"))
        if name == "scan":
            sub.add_argument(
                "path",
                type=Path,
                nargs="?",
                default=Path("."),
                help=label("Source folder", "Kaynak klasör"),
            )
        else:
            sub.add_argument("base", type=Path, help=label("Earlier version", "Önceki sürüm"))
            sub.add_argument("head", type=Path, help=label("Candidate version", "Yeni sürüm"))
    return app


def _write(content: str, path: Path | None) -> None:
    if path is None:
        sys.stdout.write(content)
        return
    try:
        with path.open("x", encoding="utf-8", newline="\n") as output:
            output.write(content)
    except FileExistsError:
        raise GuardianError("exists") from None
    except OSError:
        raise GuardianError("write") from None


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    lang: Language = (
        "tr" if "--lang=tr" in args or ("--lang", "tr") in zip(args, args[1:], strict=False) else "en"
    )
    try:
        ns = parser(lang).parse_args(args)
        lang = ns.lang
        if ns.command == "rules":
            _write(catalog(lang), ns.output)
            return 0
        if ns.command == "demo":
            report = demo(load_policy(fail_on=ns.fail_on or "never"))
        else:
            policy = load_policy(
                ns.config,
                fail_on=ns.fail_on,
                exclude=ns.exclude,
                max_kib=ns.max_kib,
                max_files=ns.max_files,
            )
            if ns.command == "scan":
                report = scan(ns.path, policy)
            else:
                report = review(ns.base, ns.head, policy)
        _write(render(report, ns.format, lang), ns.output)
        return report.status()
    except GuardianError as error:
        print("FLEX OSS Guardian — " + t(lang, error.args[0]), file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 2
    except (UnicodeError, OSError):
        print("FLEX OSS Guardian — " + t(lang, "write"), file=sys.stderr)
        return 2
