"""Helpers shared by the tests of the copies (gart-H3)."""
import json
import os
import unittest
from pathlib import Path

from gart.registry import Registry
from gart.schema import check_schema

# gart: where the local clones live, found once for every test that reads them (Q-21 b: the CI has none).
BASE = Path(os.environ.get("GART_COPIES", Path(__file__).resolve().parents[3]))


def load_clone_schema(case: unittest.TestCase, copy_dir: str, schemas_rel: str, name: str) -> dict:
    """Read `<clone>/<schemas_rel>/<name>.schema.json` and run `check_schema` on it; skip the test with no clone."""
    path = BASE / copy_dir / schemas_rel / f"{name}.schema.json"
    if not path.is_file():
        case.skipTest(f"no local clone of {copy_dir.split('-')[-1]} ({path})")
    schema = json.loads(path.read_text(encoding="utf-8"))
    check_schema(schema)
    return schema


def clone_registry(case: unittest.TestCase, copy_dir: str, schemas_rel: str) -> Registry:
    """A `Registry` over `<clone>/<schemas_rel>`; skip the test with no clone."""
    folder = BASE / copy_dir / schemas_rel
    if not folder.is_dir():
        case.skipTest(f"no local clone of {copy_dir.split('-')[-1]} ({folder})")
    return Registry(folder)
