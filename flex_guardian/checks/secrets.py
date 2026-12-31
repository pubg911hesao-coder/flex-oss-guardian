"""Look for common disclosure mistakes. No credential validation or network IO."""

from __future__ import annotations

import re
from collections.abc import Iterator

from ..model import Document, Hit

_SENSITIVE = re.compile(
    r"(?:^|_)(?:api_?key|secret(?:_?key)?|access_?key|token|password|passwd|"
    r"passphrase|private_?key|client_?secret|auth_?key|auth_?token|bot_?token)$",
    re.I,
)
_ASSIGN = re.compile(
    r"""(?<![\w-])["']?([a-zA-Z_][\w-]{0,100})["']?\s*[:=]\s*"""
    r"""(?:"([^"\n]{4,512})"|'([^'\n]{4,512})'|([^\s'"#,;]{4,512}))"""
)
_PRIVATE = re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")
_URL = re.compile(r"(?i)\b[a-z][a-z0-9+.-]{0,25}://[^/\s:@]{1,128}:([^/\s@]{1,512})@")
_SERVICE = re.compile(
    r"(?<![\w-])(?:gh[pousr]_[a-zA-Z0-9]{32,255}|github_pat_[A-Za-z0-9_]{40,255}|"
    r"sk-(?:proj-)?[A-Za-z0-9_-]{32,255}|\d{6,12}:[\w-]{32,50})(?![\w-])"
)
_DUMMY = re.compile(
    r"(?i)^(?:example|placeholder|replace[-_]?me|changeme|change[-_]me|"
    r"your[-_].*|dummy(?:[-_].*)?|redacted|none|null|true|false|x+|\*+|<.*>)$"
)


def sensitive(name: str) -> bool:
    normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).replace("-", "_")
    return bool(_SENSITIVE.search(normalized))


def literal(value: str) -> bool:
    return not (
        value.startswith(("$", "{{", "%(", "process.env.", "os.", "env(", "getenv("))
        or _DUMMY.fullmatch(value)
    )


def possible_secret(name: str, value: str, source_line: str) -> bool:
    # Python may concatenate adjacent quoted literals at parse time. A service
    # token only counts as already reported when it also occurs in raw text.
    if not (len(value) >= 4 and sensitive(name) and literal(value)):
        return False
    service = _SERVICE.search(value)
    return service is None or service[0] not in source_line


def check(doc: Document, *, fallback: bool = False) -> Iterator[Hit]:
    bare_values = doc.name.startswith(".env") or doc.name.endswith(
        (".env", ".ini", ".cfg", ".yaml", ".yml", ".properties", ".toml", ".conf")
    )
    for number, line in enumerate(doc.lines, 1):
        if _PRIVATE.search(line):
            yield Hit("SEC002", number)
        if any(literal(m[1]) for m in _URL.finditer(line)):
            yield Hit("SEC003", number)
        if _SERVICE.search(line):
            yield Hit("SEC004", number)
            continue
        # Valid Python gets syntax-aware literal checks to avoid matching strings
        # that merely contain fragments of an assignment.
        if doc.name.endswith(".py") and not fallback:
            continue
        for item in _ASSIGN.finditer(line):
            if not sensitive(item[1]):
                continue
            value = item[2] or item[3] or item[4]
            if (bare_values or item[4] is None) and literal(value):
                yield Hit("SEC001", number)
                break
