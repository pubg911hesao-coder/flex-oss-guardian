"""Run from the source tree without installing a wheel."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
