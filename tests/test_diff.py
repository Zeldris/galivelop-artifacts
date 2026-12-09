"""gart.diff/0: the table of differences between the four validator copies, and one test per row (inv. 8)."""

import copy
import json
import math
import unittest
from pathlib import Path

from gart import SchemaError, check_schema, validate
from gart.kind_id import KindId
from gart.schema import _error

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "gart" / "schemas" / "gart.diff.0.schema.json").read_text(encoding="utf-8"))
DATA = json.loads((ROOT / "docs" / "records" / "gart.diff.json").read_text(encoding="utf-8"))


def errs(instance, schema):
    return [(e.path, e.code) for e in validate(instance, schema)]


class TableTests(unittest.TestCase):
    def test_schema_is_in_the_subset(self):
        check_schema(SCHEMA)

    def test_data_validates(self):
        self.assertEqual(validate(DATA, SCHEMA), [])

    def test_kind_is_a_valid_kind_id(self):
        self.assertEqual(DATA["kind"], "gart.diff/0")
        self.assertEqual(str(KindId.parse(DATA["kind"])), "gart.diff/0")

    def test_row_ids_are_unique(self):
        ids = [row["id"] for row in DATA["rows"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_row_names_an_existing_test(self):
        for row in DATA["rows"]:
            with self.subTest(row=row["id"]):
                suite = unittest.TestLoader().loadTestsFromName(row["test"])
                tests = list(suite)
                self.assertEqual(len(tests), 1, row["test"])
                self.assertNotIn("_FailedTest", type(tests[0]).__name__, row["test"])
                cls_name, method = row["test"].split(".")[-2:]
                self.assertIn(method, dir(globals()[cls_name]))

    def test_every_test_of_rowtests_has_a_row(self):
        named = {row["test"].rsplit(".", 1)[1] for row in DATA["rows"]}
        methods = {m for m in dir(RowTests) if m.startswith("test_")}
        self.assertEqual(methods, named)

    def test_exception_without_reason_fails(self):
        for resolution in ("exception", "rule"):
            with self.subTest(resolution=resolution):
                bad = copy.deepcopy(DATA)
                row = bad["rows"][0]
                row["resolution"] = resolution
                row.pop("reason", None)
                self.assertEqual(errs(bad, SCHEMA), [("/rows/0", "required")])
                self.assertEqual(validate(bad, SCHEMA)[0].params, {"name": "reason"})

    def test_stricter_without_reason_is_fine(self):
        ok = copy.deepcopy(DATA)
        ok["rows"][0]["resolution"] = "stricter"
        ok["rows"][0].pop("reason", None)
        self.assertEqual(validate(ok, SCHEMA), [])

    def test_unknown_resolution_and_bad_commit_fail(self):
        bad = copy.deepcopy(DATA)
        bad["rows"][0]["resolution"] = "looser"
        bad["copies"]["oi"]["commit"] = "XYZ"
        self.assertEqual(errs(bad, SCHEMA), [("/copies/oi/commit", "pattern"), ("/rows/0/resolution", "enum")])


class RowTests(unittest.TestCase):
    def test_e1_unknown_code(self):
        with self.assertRaises(AssertionError) as cm:
            _error("", "bogus", {})
        self.assertIn("'bogus'", str(cm.exception))

    def test_e2_validate_checks_schema(self):
        with self.assertRaises(SchemaError) as cm:
            validate(1, {"nope": 1})
        self.assertIn("unsupported keyword 'nope'", str(cm.exception))

    def test_e3_cyclic_ref(self):
        schema = {"$ref": "#/$defs/a", "$defs": {"a": {"$ref": "#/$defs/a"}}}
        with self.assertRaises(SchemaError) as cm:
            validate(1, schema)
        self.assertIn("cyclic", str(cm.exception))

    def test_e12_cycle_through_applicators(self):
        schema = {"if": {"type": "string"}, "then": {"$ref": "#"}}
        with self.assertRaises(SchemaError) as cm:
            check_schema(schema)
        self.assertIn("cyclic reference", str(cm.exception))

    def test_e4_empty_enum(self):
        with self.assertRaises(SchemaError) as cm:
            check_schema({"enum": []})
        self.assertIn("non-empty", str(cm.exception))

    def test_e5_empty_type(self):
        with self.assertRaises(SchemaError) as cm:
            check_schema({"type": []})
        self.assertIn("must not be an empty list", str(cm.exception))

    def test_e6_keyword_shapes(self):
        for schema, text in (
            ({"minimum": "1"}, "finite number"), ({"maximum": True}, "finite number"),
            ({"minLength": -1}, "non-negative integer"), ({"maxItems": 1.5}, "non-negative integer"),
            ({"required": "a"}, "list of strings"),
        ):
            with self.subTest(schema=schema), self.assertRaises(SchemaError) as cm:
                check_schema(schema)
            self.assertIn(text, str(cm.exception))

    def test_e7_non_object_properties(self):
        for key in ("properties", "$defs"):
            with self.subTest(key=key), self.assertRaises(SchemaError) as cm:
                check_schema({key: []})
            self.assertIn("must be an object", str(cm.exception))

    def test_e8_root_ref(self):
        schema = {"type": "object", "properties": {"n": {"type": "integer"}, "child": {"$ref": "#"}}}
        self.assertEqual(validate({"n": 1, "child": {"n": 2, "child": {}}}, schema), [])
        self.assertEqual(errs({"child": {"child": {"n": "x"}}}, schema), [("/child/child/n", "type")])

    def test_e9_annotations_union(self):
        schema = {"$schema": "x", "$id": "y", "title": "t", "description": "d", "default": 1,
                  "examples": [1], "$comment": "c", "const": 1, "minProperties": 0, "propertyNames": True,
                  "$defs": {}}
        check_schema(schema)
        self.assertEqual(validate(1, schema), [])

    def test_e10_boolean_subschemas(self):
        self.assertEqual(validate(1, True), [])
        self.assertEqual(validate(1, False)[0].code, "false")
        schema = {"properties": {"a": False, "b": True}}
        self.assertEqual(errs({"a": 1, "b": 1}, schema), [("/a", "false")])

    def test_e11_error_order(self):
        schema = {"required": ["z", "a"], "properties": {"b": {"type": "string", "minLength": 5},
                                                         "a": {"type": "integer"}}}
        got = errs({"b": 1, "a": "x"}, schema)
        self.assertEqual(got, [("", "required"), ("/a", "type"), ("/b", "type")])
        self.assertEqual(got, sorted(got))
        self.assertEqual(errs({"a": "x", "b": 1}, schema), got)

    def test_n1_non_finite_numbers(self):
        for bad in (math.inf, -math.inf, math.nan):
            with self.subTest(value=bad):
                self.assertEqual(errs(bad, {"type": "number"}), [("", "type")])
        with self.assertRaises(SchemaError) as cm:
            check_schema({"minimum": math.inf})
        self.assertIn("finite number", str(cm.exception))

    def test_n2_pattern_ascii_and_end(self):
        self.assertEqual(errs("a\n", {"pattern": "^a$"}), [("", "pattern")])
        self.assertEqual(validate("a", {"pattern": "^a$"}), [])
        self.assertEqual(errs("café", {"pattern": "^\\w+$"}), [("", "pattern")])
        self.assertEqual(errs("a\u2028b", {"pattern": "^a.b$"}), [("", "pattern")])
        self.assertEqual(validate("\ufeff", {"pattern": "^\\s$"}), [])
        self.assertEqual(errs("x", {"pattern": "[]"}), [("", "pattern")])
        self.assertEqual(validate("\n", {"pattern": "^[^]$"}), [])

    def test_n4_depth_not_recursion(self):
        schema = {"$defs": {"n": {"allOf": [{"if": True, "then": {"items": {"$ref": "#/$defs/n"}}}]}}, "$ref": "#/$defs/n"}
        inst = []
        for _ in range(255):
            inst = [inst]
        got = validate(inst, schema)
        self.assertTrue(got and {e.code for e in got} == {"depth"})
        self.assertEqual(got[0].params, {"limit": 256})

    def test_n5_duplicate_errors(self):
        schema = {"$defs": {"r": {"required": ["a", "b"]}}, "$ref": "#/$defs/r", "required": ["b", "a"]}
        self.assertEqual([e.params["name"] for e in validate({}, schema)], ["a", "b"])

    def test_n6_non_finite_anywhere(self):
        for inst in ({"x": float("nan")}, [float("inf")], float("nan")):
            got = validate(inst, {})
            self.assertEqual([(e.code, e.params) for e in got], [("type", {"expected": "finite number"})])

    def test_n3_pointer_paths(self):
        schema = {"properties": {"a": {"items": {"type": "string"}}, "a/b": {"type": "string"}}}
        self.assertEqual(errs({"a": ["x", 1]}, schema), [("/a/1", "type")])
        self.assertEqual(errs({"a/b": 1}, schema), [("/a~1b", "type")])

    def test_a1_gimg_keywords(self):
        self.assertEqual(errs({"a": 1, "b": 2}, {"maxProperties": 1}), [("", "maxProperties")])
        err = validate({"a": 1}, {"dependentRequired": {"a": ["b"]}})[0]
        self.assertEqual((err.path, err.code, err.params), ("", "dependentRequired", {"name": "b", "trigger": "a"}))

    def test_a2_gvoice_keywords(self):
        self.assertEqual(errs(5, {"allOf": [{"type": "integer"}, {"maximum": 3}]}), [("", "maximum")])
        schema = {"if": {"type": "string"}, "then": {"minLength": 2}, "else": {"minimum": 10}}
        self.assertEqual(errs("a", schema), [("", "minLength")])
        self.assertEqual(errs(5, schema), [("", "minimum")])
        self.assertEqual(validate(12, schema), [])


if __name__ == "__main__":
    unittest.main()
