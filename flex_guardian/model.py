"""Shared types. Reports intentionally have no field for source snippets."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Literal

Language = Literal["en", "tr"]
LEVELS = ("low", "medium", "high")
THRESHOLDS = LEVELS + ("never",)


@dataclass(frozen=True, slots=True)
class Rule:
    id: str
    level: str
    en: tuple[str, str]
    tr: tuple[str, str]

    def describe(self, lang: Language) -> tuple[str, str]:
        return self.tr if lang == "tr" else self.en


@dataclass(frozen=True, slots=True)
class Document:
    path: str
    text: str = field(repr=False)
    lines: tuple[str, ...] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "lines", tuple(self.text.splitlines()))

    @property
    def name(self) -> str:
        return PurePosixPath(self.path).name.lower()


@dataclass(frozen=True, slots=True)
class Hit:
    rule_id: str
    line: int
    # Optional context for structured files where the whole line is unhelpful.
    context: str | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class Finding:
    path: str
    line: int
    rule: Rule
    # Internal, scoped to one run. Never serialize this object with asdict().
    identity: bytes = field(repr=False)


@dataclass(frozen=True, slots=True)
class Problem:
    path: str
    reason: str
    side: str = ""


@dataclass(slots=True)
class Report:
    mode: str = "scan"
    scanned: int = 0
    ignored: int = 0
    binary: int = 0
    links: int = 0
    findings: list[Finding] = field(default_factory=list)
    problems: list[Problem] = field(default_factory=list)
    existing: int = 0
    removed: int = 0
    baseline_scanned: int = 0
    changed: int = 0
    threshold: str = "high"

    def counts(self) -> dict[str, int]:
        return {level: sum(f.rule.level == level for f in self.findings) for level in reversed(LEVELS)}

    def status(self) -> int:
        """Incomplete checks take precedence over the finding threshold."""
        if self.problems:
            return 2
        threshold = THRESHOLDS.index(self.threshold)
        return int(any(LEVELS.index(f.rule.level) >= threshold for f in self.findings))


class GuardianError(Exception):
    """A user-correctable error. Arguments are safe keys for localized messages."""


class InvalidDocument(Exception):
    """A rule could not read a structured file. Never include parser text."""
