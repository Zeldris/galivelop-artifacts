"""Inv. 8: the current schemas of each copy pass `Registry` (gart-H3, gart-H4, Q-21 b).

Reads the local clones next to this repo (or under `GART_COPIES`) and skips a copy whose clone is missing, so the CI
(which has no clones) skips it. The lasting check moves to each consumer's own CI in gart-H7/H8. Measured result:
docs/records/gart-H3-inventario.md (paso 5).
"""

import unittest
from pathlib import Path

from gart.registry import Registry
from gart.schema import SchemaError
from tests.copies import BASE  # gart: one place for the clone path

COPIES = {
    "gimg": "galivelop-image-generator/gimg/schemas",
    "gvoice": "galivelop-voice-generator/gvoice/schemas",
    "gdev": "galivelop-developer/gdev/schemas",
    "oi": "galivelop-client-catcher/opportunity_intel/schemas",
}


def failures(folder: Path) -> dict:
    """{file name: error} of every schema the Registry of `folder` rejects."""
    out = {}
    reg = Registry(folder)
    for name in reg.names():
        try:
            reg.schema(name)
        except SchemaError as exc:
            out[f"{name}.schema.json"] = str(exc)
    return out


def unreachable(folder: Path) -> list:
    """Schema files the Registry does not list (subfolders, names it does not accept)."""
    listed = {f"{n}.schema.json" for n in Registry(folder).names()}
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*.schema.json")
                  if str(p.relative_to(folder)) not in listed)


class RealSchemaTests(unittest.TestCase):
    def test_each_copy_passes_the_registry(self):
        for copy, rel in COPIES.items():
            with self.subTest(copy=copy):
                folder = BASE / rel
                if not folder.is_dir():
                    self.skipTest(f"no local clone of {copy} at {folder}")
                self.assertTrue(Registry(folder).names(), f"{folder} has no schemas")
                self.assertEqual(unreachable(folder), [], f"{copy}: schemas the Registry does not see")
                self.assertEqual(failures(folder), {}, f"{copy}: schemas gart rejects")
                # gart: no `check()`: the copies have no fingerprints.json yet (gdev has the stable `gdev.event/1`); gart-H8


if __name__ == "__main__":
    unittest.main()
