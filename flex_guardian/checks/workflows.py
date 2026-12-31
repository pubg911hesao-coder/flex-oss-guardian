"""Recognize common block-style Actions fields without evaluating YAML tags."""

import re
from collections.abc import Iterator

from ..model import Document, Hit

_FIELD = re.compile(r"""^(\s*)(?:-\s+)?(uses|permissions)\s*:\s*['"]?([^"'\s#]+)""", re.I)
_PIN = re.compile(r"@[a-f0-9]{40}$", re.I)


def _credentials_disabled(lines: tuple[str, ...], start: int, indent: int) -> bool:
    for i in range(start, min(len(lines), start + 80)):
        line = lines[i]
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        if len(line) - len(stripped) <= indent:
            break
        if re.match(r"""persist-credentials\s*:\s*['"]?false['"]?\s*(?:#.*)?$""", stripped, re.I):
            return True
    return False


def check(doc: Document) -> Iterator[Hit]:
    if not (doc.path.startswith(".github/workflows/") and doc.name.endswith((".yml", ".yaml"))):
        return
    for number, line in enumerate(doc.lines, 1):
        item = _FIELD.match(line)
        if not item:
            continue
        field, value = item[2].lower(), item[3]
        if field == "permissions":
            if value == "write-all":
                yield Hit("CI002", number)
            continue
        if value.startswith(("./", "docker://")):
            continue
        if not _PIN.search(value):
            yield Hit("CI001", number)
        # A named step has uses and with at the same indentation.
        step_indent = len(item[1]) - (0 if line.lstrip().startswith("-") else 2)
        if value.lower().startswith("actions/checkout@") and not _credentials_disabled(
            doc.lines, number, step_indent
        ):
            yield Hit("CI003", number)
