"""Checks of the release of a `v*` tag (gart-H11, Q-43), the same ones the CI runs.

Usage: python3 scripts/release_check.py --tag vX.Y.Z [--table GENERATED.json] [--releases DIR]

- The tag must be `v` + `gart.__version__`; if not, exit 1 and stderr says both.
- With `--table` (the `VENDOR.json` of a fresh `gart vendor`): if `<DIR>/<version>.vendor.json` already exists (`--releases`,
  default docs/releases) it must be byte for byte the same, else exit 1 and stderr names it. If it does not exist, fine:
  the CI then publishes the table as an artifact of the workflow; it never pushes it.
- Exit 2 for a usage error or an unreadable file. Standard library only.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def check_tag(tag: str, version: str) -> str | None:
    """The problem of a tag that is not `v<version>`, or None."""
    if tag != f"v{version}":
        return f"the tag {tag} does not match gart.__version__ {version} (expected v{version})"
    return None


def check_table(generated: bytes, existing: Path, version: str) -> str | None:
    """The problem of a published table that differs from the `generated` one, or None (also when none is published yet)."""
    if existing.exists() and existing.read_bytes() != generated:
        return f"{existing} differs from the table that `gart vendor` makes now for version {version}"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tag", required=True)
    parser.add_argument("--table")
    parser.add_argument("--releases", default=str(ROOT / "docs" / "releases"))
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code or 0)
    from gart import __version__

    problem = check_tag(args.tag, __version__)
    if problem is None and args.table is not None:
        try:
            generated = Path(args.table).read_bytes()
        except OSError as exc:
            print(f"cannot read {args.table}: {exc}", file=sys.stderr)
            return 2
        problem = check_table(generated, Path(args.releases) / f"{__version__}.vendor.json", __version__)
    if problem:
        print(problem, file=sys.stderr)
        return 1
    print(f"release {args.tag}: fine")
    return 0


if __name__ == "__main__":
    sys.exit(main())
