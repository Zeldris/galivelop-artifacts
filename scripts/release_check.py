"""Checks of the release of a `v*` tag (gart-H11, Q-43), the same ones the CI runs.

Usage: python3 scripts/release_check.py --tag vX.Y.Z [--table GENERATED.json] [--releases DIR]

- The tag must be `v` + `gart.__version__`; if not, exit 1 and stderr says both.
- With `--table` (the `VENDOR.json` of a fresh `gart vendor`): if `<DIR>/<version>.vendor.json` already exists (`--releases`,
  default docs/releases) it must be byte for byte the same, else exit 1 and stderr names it. If it does not exist, fine:
  the CI then publishes the table as an artifact of the workflow; it never pushes it.
- Exit 2 for a usage error or an unreadable file. Standard library only.

The table is committed after its tag, so the CI of the tag never sees it: `check_published` is what checks the committed
tables, from a test of gart (`tests/test_release_check.py`) on every check.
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


def check_published(releases_dir: Path, version: str, table_bytes: bytes) -> list[str]:
    """The problems of the `<v>.vendor.json` files of `releases_dir` (none if there are none), sorted by file.

    The one of `version` must be byte for byte `table_bytes` (the `VENDOR.json` of a fresh `vendor_package`); the one of
    any other version must be a valid `gart.vendor/0`.
    """
    from gart.canon import CanonError, loads_strict
    from gart.registry import Registry

    suffix = ".vendor.json"
    try:
        paths = sorted(p for p in Path(releases_dir).iterdir() if p.name.endswith(suffix))
    except FileNotFoundError:
        return []
    problems: list[str] = []
    for path in paths:
        try:
            data = path.read_bytes()
        except OSError as exc:
            problems.append(f"{path}: cannot read: {exc}")
            continue
        if path.name[: -len(suffix)] == version:
            if data != table_bytes:
                problems.append(f"{path} differs from the table that `gart vendor` makes now for version {version}")
            continue
        try:
            table = loads_strict(data.decode("utf-8"))
        except (UnicodeDecodeError, CanonError) as exc:
            problems.append(f"{path}: not a valid gart.vendor/0: {exc}")
            continue
        errors = Registry(ROOT / "gart" / "schemas").validate(table, "gart.vendor.0")
        if errors:
            found = "; ".join(f"{e.path or '/'} ({e.code})" for e in errors[:3])
            problems.append(f"{path}: not a valid gart.vendor/0: {found}")
    return problems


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
