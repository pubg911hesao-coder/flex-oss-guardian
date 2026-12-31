"""Read an explicitly selected, trusted TOML policy. No project auto-discovery."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from .catalog import BY_ID
from .model import THRESHOLDS, GuardianError


@dataclass(frozen=True, slots=True)
class Policy:
    fail_on: str = "high"
    exclude: tuple[str, ...] = ()
    disable: tuple[str, ...] = ()
    max_kib: int = 1024
    max_files: int = 20000

    def __post_init__(self) -> None:
        if self.fail_on not in THRESHOLDS:
            raise GuardianError("bad_threshold")
        for value, maximum in ((self.max_kib, 4096), (self.max_files, 100000)):
            if type(value) is not int or not 1 <= value <= maximum:
                raise GuardianError("bad_limit")
        for seq in (self.exclude, self.disable):
            if not isinstance(seq, tuple) or not all(type(x) is str and x.strip() for x in seq):
                raise GuardianError("bad_list")
        if not set(self.disable) <= BY_ID.keys():
            raise GuardianError("bad_rule")


def load_policy(filename: Path | None = None, **overrides: object) -> Policy:
    data = {}
    if filename is not None:
        try:
            with filename.open("rb") as stream:
                raw = stream.read(65537)
            if len(raw) > 65536:
                raise GuardianError("bad_config")
            document = tomllib.loads(raw.decode("utf-8-sig"))
        except (OSError, ValueError, RecursionError):
            raise GuardianError("bad_config") from None
        if set(document) != {"guardian"} or not isinstance(document["guardian"], dict):
            raise GuardianError("bad_config")
        data = document["guardian"]
        if not data.keys() <= {"fail_on", "disable", "exclude", "max_kib", "max_files"}:
            raise GuardianError("bad_config")
        for key in ("exclude", "disable"):
            if key in data:
                if not isinstance(data[key], list):
                    raise GuardianError("bad_list")
                data[key] = tuple(data[key])
    policy = Policy(**data)
    chosen = {k: v for k, v in overrides.items() if v is not None}
    if "exclude" in chosen:
        chosen["exclude"] = policy.exclude + tuple(chosen["exclude"])
    return replace(policy, **chosen)
