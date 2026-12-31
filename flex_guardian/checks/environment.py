"""Cross-file checks. Keep variable names and ignore patterns only in memory."""

import fnmatch
import re
from collections.abc import Iterator
from dataclasses import dataclass, field

from ..model import Document, Hit

_KEY = re.compile(r"^\s*(?:export\s+)?([A-Za-z_]\w*)\s*=")
_EXAMPLES = ("example", "sample", "template", "dist")


@dataclass(slots=True)
class Environment:
    template: set[str] | None = None
    ignores: tuple[str, ...] = ()
    variables: dict[tuple[str, str], int] = field(default_factory=dict)
    local: list[str] = field(default_factory=list)

    def observe(self, doc: Document) -> None:
        if doc.path == ".env.example":
            self.template = {m[1] for line in doc.lines if (m := _KEY.match(line))}
        elif doc.path == ".gitignore":
            self.ignores = tuple(s.strip() for s in doc.lines if s.strip() and not s.startswith("#"))
        elif (doc.name == ".env" or doc.name.startswith(".env.")) and not doc.name.endswith(_EXAMPLES):
            self.local.append(doc.path)

    def use(self, path: str, name: str, line: int) -> None:
        self.variables.setdefault((path, name), line)

    def _ignored(self, path: str) -> bool:
        result = False
        for line in self.ignores:
            pattern = line.removeprefix("!")
            subject = path if "/" in pattern else path.rsplit("/", 1)[-1]
            if fnmatch.fnmatchcase(subject, pattern.removeprefix("/")):
                result = not line.startswith("!")
        return result

    def findings(self) -> Iterator[tuple[str, Hit]]:
        for path in self.local:
            if not self._ignored(path):
                yield path, Hit("ENV002", 1, path)
        if self.template is not None:
            for (path, name), line in self.variables.items():
                if name not in self.template:
                    yield path, Hit("ENV001", line, name)
