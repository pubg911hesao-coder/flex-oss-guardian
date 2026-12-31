"""Policy checks on requirements files. Never resolve or install packages."""

import re
from collections.abc import Iterator

from ..model import Document, Hit

_REQUIREMENT = re.compile(r"^[\w.-]+(?:\[[^]]+\])?\s*(.*)$")
_COMMIT = re.compile(r"@[a-fA-F0-9]{40}(?:$|[?#\s])")
_INSECURE = re.compile(r"(?i)\bhttp://")


def git_reference(value: str) -> bool:
    return value.lower().startswith(("git+", "git://", "git@", "github:", "gitlab:", "bitbucket:"))


def source_check(value: str) -> str | None:
    if _INSECURE.search(value):
        return "DEP002"
    if git_reference(value) and not _COMMIT.search(value):
        return "DEP004"
    return None


def check(doc: Document) -> Iterator[Hit]:
    if not (
        doc.name.endswith((".txt", ".in"))
        and (
            doc.name.startswith(("requirements", "constraints"))
            or "requirements" in doc.path.lower().split("/")[:-1]
        )
    ):
        return
    for number, raw in enumerate(doc.lines, 1):
        line = raw.strip().split(" #", 1)[0].strip()
        if not line or line.startswith("#"):
            continue
        if re.match(r"^--trusted-host(?:\s|=)", line):
            yield Hit("DEP003", number)
        target = re.sub(r"^[\w.-]+(?:\[[^]]+\])?\s*@\s*(?=git\+|https?://)", "", line, count=1)
        target = re.sub(r"^(?:-e|--editable)\s+", "", target)
        issue = source_check(target)
        if issue:
            yield Hit(issue, number)
            continue
        if git_reference(target) or line.startswith(("-", ".", "/", "\\")) or "://" in line:
            continue
        spec = re.split(r";|\s--hash|\\", line, maxsplit=1)[0].strip()
        req = _REQUIREMENT.match(spec)
        if req and not re.fullmatch(r"={2,3}\s*[A-Za-z0-9_.+!-]+", req[1]):
            yield Hit("DEP001", number)
