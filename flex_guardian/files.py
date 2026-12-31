"""Deterministic, bounded traversal. Never import modules from the scanned tree."""

from __future__ import annotations

import os
import stat
from collections.abc import Iterator
from pathlib import Path

from .config import Policy
from .model import Document, Problem, Report
from .paths import EXCLUDED_DIRS, excluded, is_link, root_path

MAX_TREE_BYTES = 256 * 1024 * 1024
MAX_ENTRIES = 150000
MAX_DEPTH = 80
MAX_LINES = 100000
MAX_WIDTH = 32768


def _read(path: Path, limit: int) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise OSError("Unsupported file type")
        return stream.read(limit + 1)


def documents(path: Path, policy: Policy, report: Report) -> Iterator[Document]:
    root = root_path(path)
    stack = [(root, 0)]
    size = entries = files = 0
    limit = policy.max_kib * 1024
    while stack:
        folder, depth = stack.pop()
        rel = folder.relative_to(root).as_posix()
        if depth > MAX_DEPTH:
            report.problems.append(Problem(rel, "depth"))
            continue
        try:
            children = []
            with os.scandir(folder) as listing:
                for entry in listing:
                    entries += 1
                    if entries > MAX_ENTRIES:
                        report.problems.append(Problem(rel, "entry_limit"))
                        return
                    children.append(entry.name)
        except OSError:
            report.problems.append(Problem(rel, "read"))
            continue
        for name in sorted(children):
            target = folder / name
            rel = target.relative_to(root).as_posix()
            if excluded(rel, policy.exclude):
                report.ignored += 1
                continue
            try:
                info = target.lstat()
                if is_link(info):
                    report.links += 1
                    continue
                if stat.S_ISDIR(info.st_mode):
                    if name in EXCLUDED_DIRS or name.endswith(".egg-info"):
                        report.ignored += 1
                    else:
                        stack.append((target, depth + 1))
                    continue
                if not stat.S_ISREG(info.st_mode) or name in {".git", ".coverage"}:
                    report.ignored += 1
                    continue
                files += 1
                if files > policy.max_files:
                    report.problems.append(Problem(rel, "file_limit"))
                    return
                if info.st_size > limit:
                    report.problems.append(Problem(rel, "size"))
                    continue
                raw = _read(target, limit)
                if len(raw) > limit:
                    report.problems.append(Problem(rel, "size"))
                    continue
                size += len(raw)
                if size > MAX_TREE_BYTES:
                    report.problems.append(Problem(rel, "volume"))
                    return
                if b"\0" in raw and not raw.startswith((b"\xff\xfe", b"\xfe\xff")):
                    report.binary += 1
                    continue
                encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
                document = Document(rel, raw.decode(encoding))
            except UnicodeError:
                report.problems.append(Problem(rel, "encoding"))
                continue
            except OSError:
                report.problems.append(Problem(rel, "read"))
                continue
            if len(document.lines) > MAX_LINES or any(len(line) > MAX_WIDTH for line in document.lines):
                report.problems.append(Problem(rel, "line_limit"))
                continue
            yield document
