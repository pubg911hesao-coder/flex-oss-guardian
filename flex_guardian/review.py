"""Compare two directories without invoking Git or checking out any code."""

from __future__ import annotations

import secrets
from collections import Counter
from dataclasses import replace
from pathlib import Path

from .config import Policy
from .engine import Snapshot, snapshot
from .model import Finding, Report


def _match(item: Finding) -> tuple[str, str, bytes]:
    return item.path, item.rule.id, item.identity


def _compare(base: Snapshot, head: Snapshot) -> Report:
    old = Counter(_match(item) for item in base.report.findings)
    added = []
    for item in head.report.findings:
        key = _match(item)
        if old[key]:
            old[key] -= 1
        else:
            added.append(item)
    changes = sum(
        base.files.get(path) != head.files.get(path) for path in base.files.keys() | head.files.keys()
    )
    problems = [
        replace(p, side=side)
        for side, state in (("base", base), ("head", head))
        for p in state.report.problems
    ]
    return replace(
        head.report,
        mode="review",
        findings=added,
        problems=problems,
        existing=len(head.report.findings) - len(added),
        removed=old.total(),
        baseline_scanned=base.report.scanned,
        changed=changes,
    )


DEFAULT_POLICY = Policy()


def review(base: Path, head: Path, policy: Policy = DEFAULT_POLICY) -> Report:
    """Pair matches as a multiset so adding a duplicate still trips the gate."""
    key = secrets.token_bytes(32)
    return _compare(snapshot(base, policy, key), snapshot(head, policy, key))
