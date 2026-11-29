"""Inv. 8: the current schemas of each copy pass `gart.schema.check_schema` (gart-H3, Q-21 b).

Reads the local clones next to this repo (or under `GART_COPIES`) and skips a copy whose clone is missing, so the CI
(which has no clones) skips it. The lasting check moves to each consumer's own CI in gart-H7/H8. Measured result:
docs/records/gart-H3-inventario.md (paso 5).
"""

import json
import os
import unittest
from pathlib import Path

from gart.schema import SchemaError, check_schema

BASE = Path(os.environ.get("GART_COPIES", Path(__file__).resolve().parents[3]))
COPIES = {
    "gimg": "galivelop-image-generator/gimg/schemas",
    "gvoice": "galivelop-voice-generator/gvoice/schemas",
    "gdev": "galivelop-developer/gdev/schemas",
    "oi": "galivelop-client-catcher/opportunity_intel/schemas",
}
# What gart cannot check yet, by milestone: a `$ref` to a sibling file is the Registry's (gart-H4).
LATER = {"gart-H4": "is not local"}


def failures(folder: Path) -> dict:
    out = {}
    for path in sorted(folder.rglob("*.json")):
        try:
            check_schema(json.loads(path.read_text(encoding="utf-8")))
        except SchemaError as exc:
            out[path.name] = str(exc)
    return out


class RealSchemaTests(unittest.TestCase):
    def test_each_copy_passes_check_schema(self):
        for copy, rel in COPIES.items():
            with self.subTest(copy=copy):
                folder = BASE / rel
                if not folder.is_dir():
                    self.skipTest(f"no local clone of {copy} at {folder}")
                self.assertTrue(any(folder.rglob("*.json")), f"{folder} has no schemas")
                unexpected = {
                    name: msg for name, msg in failures(folder).items()
                    if not any(mark in msg for mark in LATER.values())
                }
                self.assertEqual(unexpected, {}, f"{copy}: schemas gart rejects")

    def test_later_marks_match_the_real_error(self):
        # The skip mark must be the reason gart gives, or the test above would excuse any failure.
        with self.assertRaises(SchemaError) as cm:
            check_schema({"$ref": "common.schema.json#/$defs/name"})
        self.assertIn(LATER["gart-H4"], str(cm.exception))


if __name__ == "__main__":
    unittest.main()
