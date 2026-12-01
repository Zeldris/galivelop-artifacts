"""Registry: names, KindId lookup, cache, sibling `$ref`, cycles and fingerprints (gart-H4, ADR 0016)."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from gart.canon import canonical_bytes
from gart.registry import Registry
from gart.schema import SchemaError, check_schema, validate

OBJ = {"type": "object"}


def fp(closure):
    return "sha256:" + hashlib.sha256(canonical_bytes(closure)).hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def put(self, name, schema, raw=None):
        (self.dir / name).write_text(raw if raw is not None else json.dumps(schema), encoding="utf-8")

    def reg(self):
        return Registry(self.dir)


class NamesTest(Base):
    def test_names_sorted_and_flat(self):
        self.put("b.schema.json", OBJ)
        self.put("company.list.input.schema.json", OBJ)
        self.put("gart.diff.0.schema.json", OBJ)
        self.put("fingerprints.json", {})
        self.put("Upper.schema.json", OBJ)
        (self.dir / "sub").mkdir()
        (self.dir / "sub" / "x.schema.json").write_text("{}")
        self.assertEqual(self.reg().names(), ["b", "company.list.input", "gart.diff.0"])

    def test_invalid_names(self):
        self.put("pack.schema.json", OBJ)
        r = self.reg()
        for bad in ("../pack", "a/b", "", "Pack", None, 3, "Pack.x"):
            with self.subTest(bad=bad), self.assertRaisesRegex(SchemaError, "invalid schema name"):
                r.schema(bad)

    def test_unknown_name(self):
        with self.assertRaisesRegex(SchemaError, r"unknown schema: 'nope'"):
            self.reg().schema("nope")
        with self.assertRaisesRegex(SchemaError, r"unknown schema: 'nope'"):
            self.reg().validate({}, "nope")

    def test_unknown_kind_id(self):
        self.put("pack.schema.json", OBJ)
        with self.assertRaisesRegex(SchemaError, r"unknown schema: 'a.b/1'"):
            self.reg().schema("a.b/1")

    def test_missing_folder(self):
        with self.assertRaisesRegex(SchemaError, "cannot read the schemas folder"):
            Registry(self.dir / "nope")


class LookupTest(Base):
    def test_by_name_and_kind_id(self):
        self.put("order.schema.json", {"$id": "shop.order/1", "type": "object"})
        r = self.reg()
        self.assertEqual(r.schema("order"), r.schema("shop.order/1"))
        self.assertEqual(r.schema("order")["$id"], "shop.order/1")

    def test_id_not_a_kind_id_is_name_only(self):
        self.put("x.schema.json", {"$id": "https://example.com/x", "type": "object"})
        self.put("y.schema.json", {"$id": 7, "type": "object"})
        r = self.reg()
        self.assertEqual(r.schema("x")["type"], "object")
        self.assertEqual(r.schema("y")["type"], "object")
        self.assertEqual(r.fingerprints(), {})

    def test_unreadable_file_does_not_break_lookup_by_kind(self):
        self.put("order.schema.json", {"$id": "shop.order/0", "type": "object"})
        self.put("junk.schema.json", None, raw="{nope")
        reg = self.reg()
        self.assertEqual(reg.schema("shop.order/0")["type"], "object")
        with self.assertRaisesRegex(SchemaError, r"unknown schema: 'shop.other/0' \(unreadable: junk.schema.json\)"):
            reg.schema("shop.other/0")
        with self.assertRaisesRegex(SchemaError, "junk.schema.json: cannot read the schema"):
            reg.schema("junk")
        with self.assertRaisesRegex(SchemaError, "junk.schema.json: cannot read the schema"):
            reg.check()

    def test_duplicate_kind_id(self):
        self.put("a.schema.json", {"$id": "shop.order/1"})
        self.put("b.schema.json", {"$id": "shop.order/1"})
        with self.assertRaisesRegex(SchemaError, r"duplicate kind id 'shop.order/1' in a.schema.json and b.schema.json"):
            self.reg().schema("shop.order/1")

    def test_schema_is_checked(self):
        self.put("bad.schema.json", {"bogus": 1})
        with self.assertRaisesRegex(SchemaError, r"bad.schema.json: .*unsupported keyword 'bogus'"):
            self.reg().schema("bad")

    def test_read_errors_name_the_file(self):
        self.put("dup.schema.json", None, raw='{"type": "object", "type": "object"}')
        self.put("junk.schema.json", None, raw="{nope")
        r = self.reg()
        for name in ("dup", "junk"):
            with self.subTest(name=name), self.assertRaisesRegex(SchemaError, f"{name}.schema.json: cannot read"):
                r.schema(name)

    def test_read_once_and_copies(self):
        self.put("pack.schema.json", {"type": "object", "properties": {"a": {"type": "string"}}})
        r = self.reg()
        first = r.schema("pack")
        first["properties"]["a"]["type"] = "integer"
        (self.dir / "pack.schema.json").unlink()
        second = r.schema("pack")  # file gone: served from the cache
        self.assertEqual(second["properties"]["a"]["type"], "string")
        self.assertIsNot(first, second)
        self.assertEqual(r.validate({"a": "x"}, "pack"), [])

    def test_validate_reports_errors(self):
        self.put("pack.schema.json", {"type": "object", "required": ["a"]})
        errs = self.reg().validate({}, "pack")
        self.assertEqual([(e.path, e.code) for e in errs], [("", "required")])


class SiblingRefTest(Base):
    def test_ref_to_pointer_whole_file_and_sibling_root(self):
        self.put("common.schema.json", {"$defs": {"id": {"type": "string", "minLength": 2}, "n": {"$ref": "#/$defs/id"}}})
        self.put("whole.schema.json", {"type": "integer"})
        self.put("pack.schema.json", {
            "type": "object",
            "properties": {
                "a": {"$ref": "common.schema.json#/$defs/id"},
                "b": {"$ref": "common.schema.json#/$defs/n"},  # its `#/$defs/id` is the sibling's, pack has no $defs
                "c": {"$ref": "whole.schema.json"},
            },
        })
        r = self.reg()
        self.assertEqual(r.validate({"a": "ab", "b": "cd", "c": 1}, "pack"), [])
        got = [(e.path, e.code) for e in r.validate({"a": "x", "b": "y", "c": "z"}, "pack")]
        self.assertEqual(got, [("/a", "minLength"), ("/b", "minLength"), ("/c", "type")])

    def test_rejected_refs(self):
        self.put("pack.schema.json", OBJ)
        leaves = ["../x.schema.json", "../../etc/passwd", "/etc/passwd", "sub/a.schema.json", "..\\x.schema.json",
                  "common.schema.json/../../x"]
        local = ["pack.json", "http://x/y.schema.json", "common.schema.json.bak", "http://x/y"]
        for ref, msg in [(r, "leaves the schemas folder") for r in leaves] + [(r, "is not local") for r in local]:
            with self.subTest(ref=ref):
                with self.assertRaisesRegex(SchemaError, msg):
                    check_schema({"properties": {"a": {"$ref": ref}}}, self.reg())

    def test_unresolved(self):
        self.put("common.schema.json", {"$defs": {}})
        r = self.reg()
        with self.assertRaisesRegex(SchemaError, "unresolved reference 'missing.schema.json'"):
            check_schema({"$ref": "missing.schema.json"}, r)
        with self.assertRaisesRegex(SchemaError, r"unresolved reference 'common.schema.json#/\$defs/x'"):
            check_schema({"$ref": "common.schema.json#/$defs/x"}, r)
        with self.assertRaisesRegex(SchemaError, "fragment must be a JSON pointer"):
            check_schema({"$ref": "common.schema.json#defs"}, r)

    def test_without_registry_file_ref_is_not_local(self):
        for fn in (check_schema, lambda s: validate({}, s)):
            with self.assertRaisesRegex(SchemaError, "is not local"):
                fn({"$ref": "common.schema.json"})

    def test_sibling_is_checked(self):
        self.put("bad.schema.json", {"bogus": 1})
        self.put("pack.schema.json", {"$ref": "bad.schema.json"})
        with self.assertRaisesRegex(SchemaError, "unsupported keyword 'bogus'"):
            self.reg().schema("pack")

    def test_cycle_between_files(self):
        self.put("a.schema.json", {"$ref": "b.schema.json"})
        self.put("b.schema.json", {"$ref": "a.schema.json"})
        r = self.reg()
        with self.assertRaisesRegex(SchemaError, "cyclic"):
            r.schema("a")
        with self.assertRaisesRegex(SchemaError, "cyclic"):
            r.validate({}, "b")
        with self.assertRaisesRegex(SchemaError, "cyclic"):
            validate({}, {"$ref": "a.schema.json"}, registry=r)

    def test_recursion_through_properties_is_fine(self):
        self.put("tree.schema.json", {"type": "object", "properties": {"kid": {"$ref": "tree.schema.json"}}})
        r = self.reg()
        self.assertEqual(r.validate({"kid": {"kid": {}}}, "tree"), [])
        self.assertEqual([e.code for e in r.validate({"kid": {"kid": 1}}, "tree")], ["type"])


class FingerprintTest(Base):
    def setUp(self):
        super().setUp()
        self.common = {"$defs": {"id": {"type": "string"}}}
        self.order = {"$id": "shop.order/1", "type": "object", "properties": {"id": {"$ref": "common.schema.json#/$defs/id"}}}
        self.put("common.schema.json", self.common)
        self.put("order.schema.json", self.order)

    def write_fps(self, data):
        self.put("fingerprints.json", data)

    def test_known_value_covers_closure(self):
        r = self.reg()
        want = fp({"order.schema.json": self.order, "common.schema.json": self.common})
        self.assertEqual(r.fingerprint("shop.order/1"), want)
        self.assertEqual(r.fingerprints(), {"shop.order/1": want})

    def test_check_ok(self):
        self.write_fps({"shop.order/1": fp({"order.schema.json": self.order, "common.schema.json": self.common})})
        self.reg().check()

    def test_unknown_kind(self):
        with self.assertRaisesRegex(SchemaError, "unknown schema: 'shop.nope/1'"):
            self.reg().fingerprint("shop.nope/1")

    def test_stable_without_entry(self):
        with self.assertRaisesRegex(SchemaError, "shop.order/1: no fingerprint"):
            self.reg().check()  # no fingerprints.json at all
        self.write_fps({})
        with self.assertRaisesRegex(SchemaError, "shop.order/1: no fingerprint"):
            self.reg().check()

    def test_no_stable_no_file_is_fine(self):
        (self.dir / "order.schema.json").unlink()
        self.put("draft.schema.json", {"$id": "shop.draft/0"})
        self.reg().check()

    def test_sibling_change_breaks_stable(self):
        self.write_fps(self.reg().fingerprints())
        self.reg().check()
        self.put("common.schema.json", {"$defs": {"id": {"type": "integer"}}})
        with self.assertRaisesRegex(SchemaError, "shop.order/1: fingerprint mismatch"):
            self.reg().check()

    def test_cyclic_closure_terminates(self):
        self.put("a.schema.json", {"$id": "shop.a/1", "properties": {"x": {"$ref": "b.schema.json"}}})
        self.put("b.schema.json", {"properties": {"x": {"$ref": "a.schema.json"}}})
        self.assertIn("shop.a/1", self.reg().fingerprints())

    def test_extra_entry(self):
        good = self.reg().fingerprints()
        self.write_fps({**good, "shop.gone/1": "sha256:00"})
        with self.assertRaisesRegex(SchemaError, "shop.gone/1: unknown kind"):
            self.reg().check()

    def test_zero_is_not_pinned(self):
        self.put("draft.schema.json", {"$id": "shop.draft/0"})
        r = self.reg()
        self.assertNotIn("shop.draft/0", r.fingerprints())
        self.write_fps({**r.fingerprints(), "shop.draft/0": r.fingerprint("shop.draft/0")})
        with self.assertRaisesRegex(SchemaError, "shop.draft/0: not stable"):
            self.reg().check()

    def test_errors_sorted_and_deterministic(self):
        self.put("z.schema.json", {"$id": "shop.z/1"})
        self.put("a.schema.json", {"$id": "shop.a/1"})
        self.write_fps({"shop.order/1": "sha256:bad", "shop.gone/2": "sha256:0"})
        messages = []
        for _ in range(2):
            with self.assertRaises(SchemaError) as cm:
                self.reg().check()
            messages.append(str(cm.exception))
        self.assertEqual(messages[0], messages[1])
        lines = messages[0].split("\n")
        self.assertEqual([l.split(":")[0] for l in lines], ["shop.a/1", "shop.gone/2", "shop.order/1", "shop.z/1"])
        self.assertIn("no fingerprint", lines[0])
        self.assertIn("unknown kind", lines[1])
        self.assertIn("fingerprint mismatch", lines[2])

    def test_check_reports_bad_schema_and_bad_file(self):
        self.put("bad.schema.json", {"bogus": 1})
        with self.assertRaisesRegex(SchemaError, "bad.schema.json: .*bogus"):
            self.reg().check()
        (self.dir / "bad.schema.json").unlink()
        self.write_fps([1])
        with self.assertRaisesRegex(SchemaError, "fingerprints.json: must be an object"):
            self.reg().check()


class SweepH15Test(Base):
    """gart-H15: the six small leftovers of gart-H4 in `gart/registry.py`."""

    def test_ref_inside_data_keywords_is_not_a_reference(self):
        self.put("a.schema.json", {"$id": "shop.a/1", "type": "object", "const": {"$ref": "nowhere.schema.json"},
                                    "default": {"$ref": "nowhere.schema.json"}, "enum": [{"$ref": "nowhere.schema.json"}],
                                    "examples": [{"$ref": "nowhere.schema.json"}]})
        self.assertTrue(self.reg().fingerprint("shop.a/1").startswith("sha256:"))

    def test_property_named_like_a_data_keyword_still_counts(self):
        self.put("a.schema.json", {"$id": "shop.a/1", "type": "object", "properties": {"default": {"$ref": "nowhere.schema.json"}}})
        with self.assertRaises(SchemaError) as cm:
            self.reg().fingerprint("shop.a/1")
        self.assertIn("nowhere.schema.json", str(cm.exception))

    def test_symlinked_schema_is_not_listed(self):
        outside = self.dir / "outside"
        outside.mkdir()
        (outside / "x.json").write_text(json.dumps(OBJ), encoding="utf-8")
        folder = self.dir / "schemas"
        folder.mkdir()
        (folder / "real.schema.json").write_text(json.dumps(OBJ), encoding="utf-8")
        (folder / "link.schema.json").symlink_to(outside / "x.json")
        self.assertEqual(Registry(folder).names(), ["real"])

    def test_fingerprint_checks_the_schema_first(self):
        self.put("a.schema.json", {"$id": "shop.a/1", "type": "object", "oneOf": []})
        with self.assertRaises(SchemaError) as cm:
            self.reg().fingerprint("shop.a/1")
        self.assertIn("oneOf", str(cm.exception))

    def test_fingerprint_checks_the_siblings_it_reaches(self):
        self.put("a.schema.json", {"$id": "shop.a/1", "$ref": "b.schema.json"})
        self.put("b.schema.json", {"oneOf": []})
        with self.assertRaises(SchemaError) as cm:
            self.reg().fingerprints()
        self.assertIn("oneOf", str(cm.exception))

    def test_sibling_is_not_public(self):
        self.assertFalse(hasattr(Registry, "sibling"))

    def test_file_name_rule_is_defined_once(self):
        import gart.registry as registry
        import gart.schema as schema

        self.assertFalse(hasattr(registry, "_NAME"))
        self.assertIs(registry.SUFFIX, schema.SUFFIX)


if __name__ == "__main__":
    unittest.main()
