"""Orchestrate checks, bounded collection and private per-run comparison keys."""

from __future__ import annotations

import hashlib
import secrets
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from .catalog import BY_ID
from .checks import CHECKS, python
from .checks.environment import Environment
from .config import Policy
from .files import documents
from .model import Document, Finding, Hit, InvalidDocument, Problem, Report

MAX_FINDINGS = 10000


@dataclass(slots=True)
class Snapshot:
    report: Report
    files: dict[str, bytes] = field(default_factory=dict, repr=False)


def _signature(text: str, key: bytes) -> bytes:
    return hashlib.blake2b(
        text.encode("utf-8", errors="surrogatepass"), key=key, digest_size=16
    ).digest()


def inspect_documents(
    stream: Iterable[Document], policy: Policy, report: Report, key: bytes
) -> Snapshot:
    """Discard text after each file. Keep signatures private to a single comparison."""
    environment = Environment()
    snapshot = Snapshot(report)
    report.threshold = policy.fail_on
    disabled = set(policy.disable)
    seen = set()

    def collect(path: str, hit: Hit, doc: Document | None = None) -> None:
        if hit.rule_id in disabled:
            return
        context = hit.context
        if context is None:
            assert doc is not None
            context = doc.lines[hit.line - 1].strip()
        identity = _signature(context, key)
        marker = path, hit.line, hit.rule_id, identity
        if marker in seen:
            return
        if len(seen) >= MAX_FINDINGS:
            raise _Full
        seen.add(marker)
        report.findings.append(Finding(path, hit.line, BY_ID[hit.rule_id], identity))

    try:
        for doc in stream:
            report.scanned += 1
            snapshot.files[doc.path] = _signature(doc.text, key)
            environment.observe(doc)
            for check in CHECKS:
                try:
                    for hit in check(doc):
                        collect(doc.path, hit, doc)
                except InvalidDocument:
                    report.problems.append(Problem(doc.path, "manifest"))
            try:
                for hit in python.check(doc, environment):
                    collect(doc.path, hit, doc)
            except InvalidDocument:
                report.problems.append(Problem(doc.path, "syntax"))
        for path, hit in environment.findings():
            collect(path, hit)
    except _Full:
        report.problems.append(Problem(".", "finding_limit"))
    report.findings.sort(key=lambda item: (item.path, item.line, item.rule.id))
    return snapshot


class _Full(Exception):
    """Stop collection when untrusted input exceeds the finding budget."""


def snapshot(path: Path, policy: Policy, key: bytes) -> Snapshot:
    report = Report()
    return inspect_documents(documents(path, policy, report), policy, report, key)


DEFAULT_POLICY = Policy()


def scan(path: Path, policy: Policy = DEFAULT_POLICY) -> Report:
    return snapshot(path, policy, secrets.token_bytes(32)).report
