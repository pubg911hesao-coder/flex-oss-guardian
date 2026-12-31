"""Conservative single-line checks on Dockerfile and Containerfile recipes."""

from collections.abc import Iterator

from ..model import Document, Hit
from .secrets import sensitive


def check(doc: Document) -> Iterator[Hit]:
    if not doc.name.startswith(("dockerfile", "containerfile")) and not doc.name.endswith(
        (".dockerfile", ".containerfile")
    ):
        return
    aliases: set[str] = set()
    root_user = None
    for number, line in enumerate(doc.lines, 1):
        parts = line.split()
        if len(parts) < 2:
            continue
        command, rest = parts[0].upper(), parts[1:]
        if command == "FROM":
            root_user = None
            args = [x for x in rest if not x.startswith("--")]
            if not args:
                continue
            image = args[0].lower()
            tail = image.split("/")[-1]
            if (
                image != "scratch"
                and image not in aliases
                and "$" not in image
                and "@" not in image
                and (":" not in tail or tail.endswith(":latest"))
            ):
                yield Hit("CTR001", number)
            if len(args) >= 3 and args[1].upper() == "AS":
                aliases.add(args[2].lower())
        elif command == "USER":
            root_user = number if rest[0].split(":")[0].lower() in ("root", "0") else None
        elif command in ("ARG", "ENV"):
            keys = [x.split("=", 1)[0] for x in rest if "=" in x] or [rest[0]]
            if any(sensitive(key) for key in keys):
                yield Hit("CTR003", number)
    if root_user is not None:
        yield Hit("CTR002", root_user)
