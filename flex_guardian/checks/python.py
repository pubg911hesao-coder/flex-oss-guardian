"""Static checks for explicit Python patterns. No imports from scanned modules."""

import ast
import warnings
from collections.abc import Iterator

from ..model import Document, Hit, InvalidDocument
from .environment import Environment
from .secrets import check as text_check
from .secrets import possible_secret, sensitive


def _dotted(node: ast.AST) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return ""
    return ".".join([node.id, *reversed(parts)])


def _exposes_value(node: ast.AST) -> bool:
    """Check direct log arguments and f-strings, avoiding wrappers such as bool()."""
    if isinstance(node, ast.Name):
        return sensitive(node.id)
    if isinstance(node, ast.Attribute):
        return sensitive(node.attr)
    if isinstance(node, ast.JoinedStr):
        return any(
            _exposes_value(part.value) for part in node.values if isinstance(part, ast.FormattedValue)
        )
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
        return isinstance(node.slice.value, str) and sensitive(node.slice.value)
    return False


def _key(node: ast.AST, environment: Environment, path: str) -> None:
    value = None
    if (
        isinstance(node, ast.Call)
        and node.args
        and _dotted(node.func) in {"os.getenv", "os.environ.get"}
    ):
        value = node.args[0]
    elif (
        isinstance(node, ast.Subscript)
        and _dotted(node.value) == "os.environ"
        and isinstance(node.ctx, ast.Load)
    ):
        value = node.slice
    if isinstance(value, ast.Constant) and isinstance(value.value, str) and value.value.isidentifier():
        environment.use(path, value.value, node.lineno)


def _literal_pairs(node: ast.AST) -> Iterator[tuple[str, ast.AST]]:
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        if node.value is None:
            return
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            if isinstance(target, ast.Name):
                yield target.id, node.value
            elif isinstance(target, ast.Attribute):
                yield target.attr, node.value
            elif (
                isinstance(target, ast.Subscript)
                and isinstance(target.slice, ast.Constant)
                and isinstance(target.slice.value, str)
            ):
                yield target.slice.value, node.value
    elif isinstance(node, ast.keyword) and node.arg:
        yield node.arg, node.value
    elif isinstance(node, ast.Dict):
        for key, value in zip(node.keys, node.values, strict=True):
            if isinstance(key, ast.Constant) and isinstance(key.value, str):
                yield key.value, value


def check(doc: Document, environment: Environment) -> Iterator[Hit]:
    if not doc.name.endswith(".py"):
        return
    try:
        with warnings.catch_warnings():
            # Compiler warnings might include the original source line.
            warnings.simplefilter("ignore")
            tree = ast.parse(doc.text)
    except (SyntaxError, ValueError, RecursionError, OverflowError):
        yield from text_check(doc, fallback=True)
        raise InvalidDocument from None
    for node in ast.walk(tree):
        _key(node, environment, doc.path)
        for name, value in _literal_pairs(node):
            if (
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
                and possible_secret(name, value.value, doc.lines[value.lineno - 1])
            ):
                yield Hit("SEC001", value.lineno, name + chr(0) + value.value)
        if not isinstance(node, ast.Call):
            continue
        function = _dotted(node.func)
        owner, _, method = function.rpartition(".")
        logging = owner.rsplit(".", 1)[-1] in {"log", "logger", "logging"} and method in {
            "debug",
            "info",
            "warning",
            "error",
            "critical",
            "exception",
            "log",
        }
        if (function == "print" or logging) and any(_exposes_value(arg) for arg in node.args):
            yield Hit("PY001", node.lineno)
        if function in {"app.run", "Flask", "FastAPI", "Starlette", "uvicorn.run"}:
            if any(
                k.arg == "debug" and isinstance(k.value, ast.Constant) and k.value.value is True
                for k in node.keywords
            ):
                yield Hit("PY002", node.lineno)
