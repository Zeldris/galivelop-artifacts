"""Schema tests of gvoice, run against `gart.schema`.

Source: galivelop-voice-generator/tests/test_schema.py at 1207b3f (read-only copy).
Skips name the milestone that owns what they test; `# gart-H6` marks dropped format_error lines. The ref and load
tests run against the local clone's schemas through `Registry` and skip without it.
"""
import tempfile
import unittest
from pathlib import Path

from gart import schema as S
from gart.i18n import format_error
from gart.registry import Registry  # gart: load_schema is Registry.schema
from tests.copies import clone_registry

CLONE = ("galivelop-voice-generator", "gvoice/schemas")


def codes(instance, sch, registry=None):
    return [(e.path, e.code) for e in S.validate(instance, sch, registry=registry)]  # gart: registry for sibling $ref


class TypeTests(unittest.TestCase):
    def test_accepts_each_type(self):
        cases = {"object": {}, "array": [], "string": "a", "integer": 3,
                 "number": 1.5, "boolean": True, "null": None}
        for name, value in cases.items():
            self.assertEqual(codes(value, {"type": name}), [], name)

    def test_rejects_wrong_type(self):
        self.assertEqual(codes("a", {"type": "integer"}), [("", "type")])

    def test_bool_is_not_integer_or_number(self):
        self.assertEqual(codes(True, {"type": "integer"}), [("", "type")])
        self.assertEqual(codes(False, {"type": "number"}), [("", "type")])

    def test_whole_float_is_integer(self):
        self.assertEqual(codes(1280.0, {"type": "integer"}), [])
        self.assertEqual(codes(1.5, {"type": "integer"}), [("", "type")])

    def test_non_finite_is_not_a_number(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            for name in ("number", "integer"):
                self.assertEqual(codes(value, {"type": name}), [("", "type")], (value, name))

    def test_int_is_number(self):
        self.assertEqual(codes(1, {"type": "number"}), [])


class KeywordTests(unittest.TestCase):
    def test_required(self):
        sch = {"type": "object", "required": ["a"]}
        self.assertEqual(codes({"a": 1}, sch), [])
        errs = S.validate({}, sch)
        self.assertEqual([(e.path, e.code, e.params["name"]) for e in errs], [("", "required", "a")])

    def test_properties_nested_path(self):
        sch = {"properties": {"a": {"properties": {"b": {"type": "string"}}}}}
        self.assertEqual(codes({"a": {"b": "x"}}, sch), [])
        self.assertEqual(codes({"a": {"b": 1}}, sch), [("/a/b", "type")])

    def test_additional_properties_false(self):
        sch = {"properties": {"a": {}}, "additionalProperties": False}
        self.assertEqual(codes({"a": 1}, sch), [])
        self.assertEqual(codes({"a": 1, "z": 2}, sch), [("/z", "additionalProperties")])

    def test_additional_properties_schema(self):
        sch = {"additionalProperties": {"type": "integer"}}
        self.assertEqual(codes({"x": 1}, sch), [])
        self.assertEqual(codes({"x": "s"}, sch), [("/x", "type")])

    def test_property_names(self):
        sch = {"propertyNames": {"pattern": "^[a-z]+$"}}
        self.assertEqual(codes({"abc": 1}, sch), [])
        self.assertEqual(codes({"AB": 1}, sch), [("/AB", "propertyNames")])

    def test_min_properties(self):
        sch = {"minProperties": 1}
        self.assertEqual(codes({"a": 1}, sch), [])
        self.assertEqual(codes({}, sch), [("", "minProperties")])

    def test_items_and_array_limits(self):
        sch = {"items": {"type": "integer"}, "minItems": 1, "maxItems": 2}
        self.assertEqual(codes([1, 2], sch), [])
        self.assertEqual(codes([], sch), [("", "minItems")])
        self.assertEqual(codes([1, 2, 3], sch), [("", "maxItems")])
        self.assertEqual(codes([1, "x"], sch), [("/1", "type")])

    def test_enum(self):
        sch = {"enum": ["a", "b"]}
        self.assertEqual(codes("a", sch), [])
        self.assertEqual(codes("c", sch), [("", "enum")])

    def test_enum_and_const_do_not_equate_bool_and_number(self):
        self.assertEqual(codes(True, {"enum": [1]}), [("", "enum")])
        self.assertEqual(codes(0, {"enum": [False]}), [("", "enum")])
        self.assertEqual(codes(1, {"enum": [1.0]}), [])
        self.assertEqual(codes(True, {"const": 1}), [("", "const")])
        self.assertEqual(codes([True], {"const": [1]}), [("", "const")])
        self.assertEqual(codes({"a": [1]}, {"const": {"a": [1.0]}}), [])
        self.assertEqual(codes({"a": False}, {"enum": [{"a": 0}]}), [("", "enum")])

    def test_false_schema(self):
        self.assertEqual(codes(1, {"properties": {"a": False}, "required": []}), [])
        self.assertEqual(codes({"a": 1}, {"properties": {"a": False}}), [("/a", "false")])
        err = S.validate({"a": 1}, {"properties": {"a": False}})[0]
        self.assertEqual(format_error(err, "en"), "/a: no value is allowed here")  # gart-H6

    def test_unlisted_code_is_an_internal_error(self):
        with self.assertRaises(AssertionError):
            S._error("", "bogus", {})  # gart.diff E1: now gart.schema._error

    def test_pattern_dollar_is_ecma_end_of_input(self):
        sch = {"pattern": "^[a-z]+$"}
        self.assertEqual(codes("abc", sch), [])
        self.assertEqual(codes("abc\n", sch), [("", "pattern")])
        self.assertEqual(codes("a$", {"pattern": "^a[$]$"}), [])
        self.assertEqual(codes("a$", {"pattern": "^a\\$$"}), [])

    def test_pattern_digit_is_ascii(self):
        self.assertEqual(codes("\u0661", {"pattern": "^\\d$"}), [("", "pattern")])
        self.assertEqual(codes("1", {"pattern": "^\\d$"}), [])

    def test_const(self):
        self.assertEqual(codes(1, {"const": 1}), [])
        self.assertEqual(codes(2, {"const": 1}), [("", "const")])

    def test_pattern_uses_search(self):
        self.assertEqual(codes("xxabxx", {"pattern": "ab"}), [])
        self.assertEqual(codes("xx", {"pattern": "ab"}), [("", "pattern")])

    def test_string_length(self):
        sch = {"minLength": 2, "maxLength": 3}
        self.assertEqual(codes("ab", sch), [])
        self.assertEqual(codes("a", sch), [("", "minLength")])
        self.assertEqual(codes("abcd", sch), [("", "maxLength")])

    def test_number_bounds(self):
        sch = {"minimum": 1, "maximum": 3}
        self.assertEqual(codes(2, sch), [])
        self.assertEqual(codes(0, sch), [("", "minimum")])
        self.assertEqual(codes(4, sch), [("", "maximum")])

    def test_ref(self):
        sch = {"properties": {"a": {"$ref": "#/$defs/n"}},
               "$defs": {"n": {"type": "integer", "minimum": 5}}}
        self.assertEqual(codes({"a": 5}, sch), [])
        self.assertEqual(codes({"a": 1}, sch), [("/a", "minimum")])

    def test_path_escapes_pointer_chars(self):
        sch = {"additionalProperties": {"type": "integer"}}
        self.assertEqual(codes({"a/b": "x"}, sch), [("/a~1b", "type")])

    def test_many_errors_at_once(self):
        sch = {"required": ["r"], "properties": {"a": {"type": "integer"}, "b": {"minimum": 3}},
               "additionalProperties": False}
        got = sorted(codes({"a": "x", "b": 1, "z": 0}, sch))
        self.assertEqual(got, sorted([("", "required"), ("/a", "type"),
                                      ("/b", "minimum"), ("/z", "additionalProperties")]))


class SchemaCheckTests(unittest.TestCase):
    def test_unknown_keyword_rejected(self):
        with self.assertRaises(S.SchemaError) as cm:
            S.check_schema({"properties": {"a": {"oneOf": []}}})
        self.assertIn("oneOf", str(cm.exception))

    def test_annotations_allowed(self):
        S.check_schema({"title": "t", "description": "d", "default": 1, "$comment": "c",
                        "properties": {"title": {"type": "string"}}})

    def test_remote_ref_rejected(self):
        with self.assertRaises(S.SchemaError) as cm:
            S.check_schema({"$ref": "http://x/y"})
        self.assertIn("not local", str(cm.exception))

    def test_unresolved_ref(self):
        with self.assertRaises(S.SchemaError) as cm:
            S.validate(1, {"$ref": "#/$defs/missing"})
        self.assertIn("unresolved", str(cm.exception))

    def test_invalid_pattern_rejected(self):
        with self.assertRaises(S.SchemaError) as cm:
            S.check_schema({"properties": {"a": {"pattern": "("}}})
        self.assertIn("pattern", str(cm.exception))

    def test_unresolved_ref_rejected_at_load(self):
        for sch in ({"$ref": "#/$defs/missing"},
                    {"$defs": {"a": {"$ref": "#/$defs/missing"}}}):
            with self.assertRaises(S.SchemaError) as cm:
                S.check_schema(sch)
            self.assertIn("unresolved", str(cm.exception))
        S.check_schema({"$defs": {"a": {"type": "string"}}, "$ref": "#/$defs/a"})

    def test_malformed_containers_name_their_path(self):
        cases = [({"properties": []}, "#/properties"), ({"$defs": 3}, "#/$defs"),
                 ({"properties": {"a": {"enum": "x"}}}, "#/properties/a/enum"),
                 ({"required": "a"}, "#/required"), ({"required": [1]}, "#/required"),
                 ({"allOf": {}}, "#/allOf"), ({"allOf": []}, "#/allOf")]
        for sch, where in cases:
            with self.assertRaises(S.SchemaError) as cm:
                S.check_schema(sch)
            self.assertIn(where, str(cm.exception), sch)

    def test_format_error(self):
        err = S.validate({"a": 1}, {"properties": {"a": {"type": "string"}}})[0]
        self.assertEqual(format_error(err, "en"), "/a: must be of type string")
        self.assertEqual(format_error(err, "es"), "/a: debe ser de tipo string")


class RefTests(unittest.TestCase):
    def test_sibling_ref_with_pointer(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        sch = {"properties": {"k": {"$ref": "common.schema.json#/$defs/key"}}}
        S.check_schema(sch, registry=reg)  # gart: registry
        self.assertEqual(codes({"k": "a/b"}, sch, reg), [])  # gart: registry
        self.assertEqual(codes({"k": "../b"}, sch, reg), [("/k", "pattern")])  # gart: registry

    def test_sibling_ref_to_whole_schema(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        sch = {"properties": {"d": {"$ref": "design-sheet.schema.json"}}}
        S.check_schema(sch, registry=reg)  # gart: registry
        self.assertEqual(codes({"d": {"age": "old"}}, sch, reg), [])  # gart: registry
        self.assertEqual(codes({"d": {"age": 3, "zz": "x"}}, sch, reg),  # gart: registry
                         [("/d/age", "type"), ("/d/zz", "additionalProperties")])

    def test_sibling_ref_inside_sibling_uses_its_own_root(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        # voice.schema.json refs design-sheet.schema.json and common.schema.json
        self.assertEqual(codes({"reference": {"audio": "/x", "text": "t"}}, {
            "$ref": "voice.schema.json"}, reg).count(("/reference/audio", "pattern")), 1)  # gart: registry

    def test_ref_leaving_the_folder_is_rejected(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        for ref in ("../x.schema.json", "../../etc/passwd", "/etc/passwd", "sub/a.schema.json",
                    "..\\x.schema.json", "common.schema.json/../../x"):
            with self.assertRaises(S.SchemaError) as cm:
                S.check_schema({"$ref": ref}, registry=reg)  # gart: registry
            self.assertIn("leaves the schemas folder", str(cm.exception), ref)

    def test_non_schema_file_ref_is_rejected(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        for ref in ("pack.json", "http://x/y.schema.json", "common.schema.json.bak"):
            with self.assertRaises(S.SchemaError) as cm:
                S.check_schema({"$ref": ref}, registry=reg)  # gart: registry
            self.assertIn("not local", str(cm.exception), ref)

    def test_ref_that_does_not_resolve(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        for ref, why in (("nothing.schema.json", "unresolved"),
                         ("common.schema.json#/$defs/nope", "unresolved")):
            with self.assertRaises(S.SchemaError) as cm:
                S.check_schema({"$ref": ref}, registry=reg)  # gart: registry
            self.assertIn(why, str(cm.exception), ref)

    def test_ref_that_is_not_a_json_pointer(self):
        # gart: split from the test above: needs no sibling file, so it runs without the clone
        with self.assertRaises(S.SchemaError) as cm:
            S.check_schema({"$ref": "#nope"})
        self.assertIn("JSON pointer", str(cm.exception))

    def test_cyclic_ref_is_a_schema_error_not_recursion(self):
        for sch in ({"$defs": {"a": {"$ref": "#/$defs/b"}, "b": {"$ref": "#/$defs/a"}},
                     "$ref": "#/$defs/a"},
                    {"$defs": {"a": {"$ref": "#/$defs/a"}}}):
            with self.assertRaises(S.SchemaError) as cm:
                S.check_schema(sch)
            self.assertIn("cyclic", str(cm.exception))
        # gart (gart-H13, gart.diff E12): the cycle through allOf/if/then/else is caught by the static check too
        unchecked = {"$defs": {"a": {"allOf": [{"$ref": "#/$defs/a"}]}}, "$ref": "#/$defs/a"}
        with self.assertRaises(S.SchemaError) as cm:
            S.check_schema(unchecked)
        self.assertIn("cyclic", str(cm.exception))
        with self.assertRaises(S.SchemaError) as cm:  # ...and never a RecursionError
            S.validate(1, unchecked)
        self.assertIn("cyclic", str(cm.exception))

    def test_recursive_schema_over_finite_data_is_fine(self):
        tree = {"$defs": {"n": {"type": "object", "properties": {"kids": {
            "type": "array", "items": {"$ref": "#/$defs/n"}}}}}, "$ref": "#/$defs/n"}
        S.check_schema(tree)
        self.assertEqual(codes({"kids": [{"kids": [{}]}]}, tree), [])
        self.assertEqual(codes({"kids": [{"kids": 1}]}, tree), [("/kids/0/kids", "type")])


class ConditionalTests(unittest.TestCase):
    SCH = {"allOf": [
        {"if": {"required": ["t"], "properties": {"t": {"const": "a"}}}, "then": {"required": ["x"]}},
        {"if": {"required": ["t"], "properties": {"t": {"const": "b"}}},
         "then": {"properties": {"x": False}}, "else": {"required": ["y"]}},
    ]}

    def test_if_then_else(self):
        S.check_schema(self.SCH)
        self.assertEqual(codes({"t": "a", "x": 1, "y": 1}, self.SCH), [])
        self.assertEqual(codes({"t": "a", "y": 1}, self.SCH), [("", "required")])
        self.assertEqual(codes({"t": "b", "x": 1}, self.SCH), [("/x", "false")])
        self.assertEqual(codes({"t": "b"}, self.SCH), [])

    def test_else_branch_runs_when_the_condition_fails(self):
        self.assertEqual(codes({"t": "a", "x": 1}, self.SCH), [("", "required")])

    def test_all_of_collects_every_failure(self):
        sch = {"allOf": [{"required": ["a"]}, {"required": ["b"]}]}
        names = sorted(e.params["name"] for e in S.validate({}, sch))
        self.assertEqual(names, ["a", "b"])


class LoadSchemaTests(unittest.TestCase):
    def test_cached_but_callers_get_their_own_copy(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        first = reg.schema("voice")  # gart: Registry.schema
        first["properties"].clear()
        first["required"].append("zzz")
        second = reg.schema("voice")  # gart: Registry.schema
        self.assertIn("key", second["properties"])
        self.assertNotIn("zzz", second["required"])
        self.assertIsNot(second, reg.schema("voice"))  # gart: Registry.schema

    def test_load_is_read_once(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        # gart: no cache_info: copy the file to a temp folder, read it, delete it, and it still loads
        with tempfile.TemporaryDirectory() as tmp:
            src = reg._folder / "pack.schema.json"  # gart: the clone's folder
            for f in src.parent.glob("*.schema.json"):  # gart: the whole folder, pack refs common
                (Path(tmp) / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
            once = Registry(tmp)
            first = once.schema("pack")
            (Path(tmp) / "pack.schema.json").unlink()
            self.assertEqual(once.schema("pack"), first)

    def test_invalid_names_are_rejected(self):
        reg = clone_registry(self, *CLONE)  # gart: the clone's Registry
        for name in ("../pack", "a/b", "", "Pack"):
            with self.assertRaises(S.SchemaError):
                reg.schema(name)  # gart: Registry.schema


if __name__ == "__main__":
    unittest.main()
