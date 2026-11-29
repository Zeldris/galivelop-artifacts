"""gart.common/0: ContentHash, ArtifactRef, License, Timestamp and Meta (gart-H10, invariant 13)."""

import json
import tempfile
import unittest
from pathlib import Path

import gart
from gart.kind_id import PATTERN
from gart.registry import Registry
from gart.schema import check_schema, validate

SCHEMAS = Path(gart.__file__).parent / "schemas"
H = "sha256:" + "a" * 64


class CommonTest(unittest.TestCase):
    def setUp(self):
        self.reg = Registry(SCHEMAS)

    def errors(self, name, value):
        return validate(value, {"$ref": f"gart.common.0.schema.json#/$defs/{name}"}, registry=self.reg)

    def codes(self, name, value):
        return sorted({e.code for e in self.errors(name, value)})

    def test_schema_and_registry_check(self):
        check_schema(self.reg.schema("gart.common.0"), registry=self.reg)
        self.reg.check()

    def test_found_by_kind_id(self):
        self.assertEqual(self.reg.schema("gart.common/0"), self.reg.schema("gart.common.0"))

    def test_content_hash(self):
        self.assertEqual(self.errors("ContentHash", H), [])
        for bad in ("sha256:" + "A" * 64, "sha256:" + "a" * 63, "sha256:" + "a" * 64 + "\n", "md5:" + "a" * 64, 5):
            self.assertNotEqual(self.errors("ContentHash", bad), [], bad)
        self.assertEqual(self.codes("ContentHash", H[:-1]), ["pattern"])
        self.assertEqual(self.codes("ContentHash", 5), ["type"])

    def test_artifact_ref(self):
        self.assertEqual(self.errors("ArtifactRef", {"kind": "gart.diff/0", "hash": H}), [])
        self.assertEqual(self.codes("ArtifactRef", {"kind": "gart.diff/0"}), ["required"])
        self.assertEqual(self.codes("ArtifactRef", {"kind": "gart.diff/0", "hash": H, "x": 1}), ["additionalProperties"])
        self.assertEqual(self.codes("ArtifactRef", {"kind": "Gart.Diff/0", "hash": H}), ["pattern"])
        self.assertEqual(self.codes("ArtifactRef", {"kind": "gart.diff/01", "hash": H}), ["pattern"])
        self.assertEqual(self.codes("ArtifactRef", {"kind": "gart.diff/0", "hash": "sha256:zz"}), ["pattern"])
        self.assertEqual(self.codes("ArtifactRef", []), ["type"])

    def test_kind_pattern_matches_kind_id(self):
        schema = self.reg.schema("gart.common.0")
        pattern = schema["$defs"]["ArtifactRef"]["properties"]["kind"]["pattern"]
        self.assertEqual(pattern, PATTERN)

    def test_license_valid(self):
        for spdx in ("MIT", "Apache-2.0", "CC-BY-SA-4.0", "LicenseRef-Studio.1-a"):
            self.assertEqual(self.errors("License", {"spdx": spdx, "author": "Ana"}), [], spdx)

    def test_license_invalid(self):
        def lic(spdx, author="Ana"):
            return {"spdx": spdx, "author": author}
        self.assertEqual(self.codes("License", lic("MIT-ish")), ["enum"])  # invented SPDX id
        self.assertEqual(self.codes("License", lic("MIT OR Apache-2.0")), ["enum"])  # expression (inv. 13)
        self.assertEqual(self.codes("License", lic("mit")), ["enum"])
        self.assertEqual(self.codes("License", lic("LicenseRef-")), ["pattern"])
        self.assertEqual(self.codes("License", lic("LicenseRef-a b")), ["pattern"])
        self.assertEqual(self.codes("License", lic("LicenseRef-a OR MIT")), ["pattern"])
        self.assertEqual(self.codes("License", lic(5)), ["type"])
        self.assertEqual(self.codes("License", lic("MIT", "")), ["minLength"])
        self.assertEqual(self.codes("License", {"spdx": "MIT"}), ["required"])
        self.assertEqual(self.codes("License", {"author": "Ana"}), ["required"])
        self.assertEqual(self.codes("License", {**lic("MIT"), "x": 1}), ["additionalProperties"])

    def test_timestamp(self):
        for ok in ("2026-11-29T10:00:00Z", "2026-11-29T10:00:00.123Z"):
            self.assertEqual(self.errors("Timestamp", ok), [], ok)
        for bad in ("2026-11-29T10:00:00", "2026-11-29T10:00:00+01:00", "2026-11-29", "2026-11-29T10:00:00Z\n", 1):
            self.assertNotEqual(self.errors("Timestamp", bad), [], bad)

    def test_meta(self):
        self.assertEqual(self.errors("Meta", {}), [])
        self.assertEqual(self.errors("Meta", {"a": [1]}), [])
        self.assertEqual(self.codes("Meta", []), ["type"])

    def test_consumer_schema_refs_sibling(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "gart.common.0.schema.json").write_bytes((SCHEMAS / "gart.common.0.schema.json").read_bytes())
            consumer = {
                "type": "object",
                "required": ["license", "source"],
                "properties": {
                    "license": {"$ref": "gart.common.0.schema.json#/$defs/License"},
                    "source": {"$ref": "gart.common.0.schema.json#/$defs/ArtifactRef"},
                },
            }
            (folder / "gworld.pack.0.schema.json").write_text(json.dumps(consumer), encoding="utf-8")
            reg = Registry(folder)
            reg.check()
            good = {"license": {"spdx": "ISC", "author": "Ana"}, "source": {"kind": "gart.diff/0", "hash": H}}
            self.assertEqual(reg.validate(good, "gworld.pack.0"), [])
            bad = {"license": {"spdx": "MIT OR ISC", "author": "Ana"}, "source": {"kind": "gart.diff/0", "hash": "x"}}
            got = reg.validate(bad, "gworld.pack.0")
            self.assertEqual([(e.path, e.code) for e in got], [("/license/spdx", "enum"), ("/source/hash", "pattern")])


if __name__ == "__main__":
    unittest.main()
