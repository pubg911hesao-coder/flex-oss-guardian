"""Check declared Node package policy without running lifecycle scripts."""

import json
import re
from collections.abc import Iterator

from ..model import Document, Hit, InvalidDocument
from .dependencies import source_check


def check(doc: Document) -> Iterator[Hit]:
    if doc.name != "package.json":
        return
    try:
        data = json.loads(doc.text)
    except (ValueError, RecursionError):
        raise InvalidDocument from None
    if not isinstance(data, dict):
        raise InvalidDocument
    # Keep line discovery linear even on large manifests. For repeated keys
    # prefer the first declaration and fall back to the root for minified JSON.
    positions = {}
    for number, line in enumerate(doc.lines, 1):
        for key in re.finditer(r'"([@a-zA-Z0-9_/.-]{1,214})"\s*:', line):
            positions.setdefault(key[1], number)
    if (
        isinstance(data.get("name"), str)
        and data["name"].endswith("-internal")
        and data.get("private") is not True
    ):
        yield Hit("JS002", positions.get("name", 1), data["name"])
    for section in ("dependencies", "devDependencies", "optionalDependencies"):
        packages = data.get(section, {})
        if not isinstance(packages, dict):
            raise InvalidDocument
        for name, value in packages.items():
            if not isinstance(value, str):
                raise InvalidDocument
            value = value.strip()
            rule_id = source_check(value)
            if value.lower() in {"", "*", "latest", "x", "next"}:
                rule_id = "JS001"
            if rule_id:
                context = json.dumps((section, name, value))
                yield Hit(rule_id, positions.get(name, 1), context)
