"""Schema tests of oi, run against `gart.schema`.

Source: galivelop-client-catcher/tests/test_schema.py at 26f9f4b (read-only copy).
Changed assertions carry `# gart: <what changed>`; skips name the milestone (or repo) that owns what they test.
"""

import unittest

from gart.i18n import format_error, t
from gart.schema import SchemaError, check_schema, validate
from tests.copies import clone_registry


def reasons(value, schema):
    # gart: errors are (path, code, params); `.keyword` is `.code`
    return [(f.path, f.code, f.params) for f in validate(value, schema)]


class TypeKeyword(unittest.TestCase):
    def test_each_json_type_accepts_its_values(self):
        cases = {"object": {}, "array": [], "string": "", "integer": 3, "number": 2.5, "boolean": False,
                 "null": None}
        for name, value in cases.items():
            with self.subTest(type=name):
                self.assertEqual(validate(value, {"type": name}), [])

    def test_rejects_with_expected_and_actual(self):
        self.assertEqual(reasons("3", {"type": "integer"}),
                         [("", "type", {"expected": "integer"})])  # gart: path "", no `actual`

    def test_a_boolean_is_not_an_integer_nor_a_number(self):
        for name in ("integer", "number"):
            with self.subTest(type=name):
                self.assertEqual(reasons(True, {"type": name}),
                                 [("", "type", {"expected": name})])  # gart: path "", no `actual`

    def test_integer_accepts_a_whole_float_and_number_accepts_an_integer(self):
        self.assertEqual(validate(2.0, {"type": "integer"}), [])
        self.assertEqual(validate(2, {"type": "number"}), [])
        self.assertEqual(reasons(2.5, {"type": "integer"}),
                         [("", "type", {"expected": "integer"})])  # gart: path "", no `actual`

    def test_a_list_of_types(self):
        schema = {"type": ["string", "null"]}
        self.assertEqual(validate(None, schema), [])
        self.assertEqual(reasons(1, schema), [("", "type", {"expected": "string/null"})])  # gart: "/" joins, no `actual`

    def test_a_type_mismatch_stops_the_other_keywords(self):
        self.assertEqual([f.code for f in validate(5, {"type": "string", "minLength": 1, "enum": ["a"]})],  # gart: .code
                         ["type"])


class ObjectKeywords(unittest.TestCase):
    def test_required_names_the_missing_property(self):
        self.assertEqual(reasons({"a": 1}, {"required": ["a", "b"]}),
                         [("", "required", {"name": "b"})])  # gart: param `name`

    def test_properties_validates_each_value_with_its_path(self):
        schema = {"properties": {"name": {"type": "string"}}}
        self.assertEqual(reasons({"name": 7}, schema),
                         [("/name", "type", {"expected": "string"})])  # gart: JSON Pointer path, no `actual`

    def test_additional_properties_false_names_the_extra(self):
        schema = {"properties": {"a": {}}, "additionalProperties": False}
        self.assertEqual(validate({"a": 1}, schema), [])
        # gart: the error sits at the extra property's path (`/z`), param `name`
        self.assertEqual(reasons({"a": 1, "z": 2}, schema), [("/z", "additionalProperties", {"name": "z"})])

    def test_additional_properties_allowed_by_default(self):
        self.assertEqual(validate({"z": 2}, {"properties": {"a": {}}}), [])

    def test_additional_properties_as_a_schema(self):
        schema = {"properties": {"a": {}}, "additionalProperties": {"type": "integer"}}
        self.assertEqual(validate({"a": "x", "b": 1}, schema), [])
        self.assertEqual(reasons({"b": "x"}, schema), [("/b", "type", {"expected": "integer"})])  # gart: path, no `actual`


class EnumKeyword(unittest.TestCase):
    def test_lists_the_allowed_values(self):
        self.assertEqual(reasons(4, {"enum": [1, 2, "tres"]}), [("", "enum", {"allowed": '1, 2, "tres"'})])  # gart: path ""

    def test_compares_as_json(self):
        self.assertEqual(validate(1.0, {"enum": [1]}), [])
        self.assertEqual([f.code for f in validate(True, {"enum": [1]})], ["enum"])  # gart: .code
        self.assertEqual([f.code for f in validate(1, {"enum": [True]})], ["enum"])  # gart: .code
        self.assertEqual(validate({"a": [1]}, {"enum": [{"a": [1]}]}), [])


class StringKeywords(unittest.TestCase):
    def test_pattern_searches_and_names_the_pattern(self):
        self.assertEqual(validate("xx-ab", {"pattern": "ab"}), [])  # search, not match (JSON Schema)
        self.assertEqual(reasons("abc", {"pattern": "^[0-9]+$"}), [("", "pattern", {"pattern": "^[0-9]+$"})])  # gart: path ""

    def test_dollar_is_the_end_of_the_string_as_in_json_schema(self):
        # Python's `$` also matches before a final newline: "acme\n" must not pass an anchored id pattern
        self.assertEqual(reasons("acme\n", {"pattern": "^[a-z]+$"}), [("", "pattern", {"pattern": "^[a-z]+$"})])  # gart: path ""
        self.assertEqual(validate("a$b", {"pattern": "^a[$]b$"}), [])  # `$` inside a class or escaped is literal
        self.assertEqual(validate("a$", {"pattern": r"a\$"}), [])
        self.assertEqual(validate("x-ab\nz", {"pattern": "ab"}), [])  # unanchored: still a search

    def test_min_and_max_length(self):
        self.assertEqual(reasons("", {"minLength": 1}), [("", "minLength", {"limit": 1})])  # gart: path ""
        self.assertEqual(reasons("abc", {"maxLength": 2}), [("", "maxLength", {"limit": 2})])  # gart: path ""
        self.assertEqual(validate("ab", {"minLength": 2, "maxLength": 2}), [])

    def test_string_keywords_ignore_other_types(self):
        self.assertEqual(validate(5, {"pattern": "^a$", "minLength": 3}), [])


class ArrayKeywords(unittest.TestCase):
    def test_items_validates_each_with_its_index(self):
        self.assertEqual(reasons(["a", 2, "c"], {"items": {"type": "string"}}),
                         [("/1", "type", {"expected": "string"})])  # gart: `$[1]` is `/1`, no `actual`

    def test_min_and_max_items(self):
        self.assertEqual(reasons([], {"minItems": 1}), [("", "minItems", {"limit": 1})])  # gart: path ""
        self.assertEqual(reasons([1, 2, 3], {"maxItems": 2}), [("", "maxItems", {"limit": 2})])  # gart: path ""

    def test_nested_paths(self):
        schema = {"properties": {"rows": {"items": {"required": ["id"]}}}}
        self.assertEqual(reasons({"rows": [{"id": 1}, {}]}, schema),
                         [("/rows/1", "required", {"name": "id"})])  # gart: `$.rows[1]` is `/rows/1`, param `name`


class NumberKeywords(unittest.TestCase):
    def test_minimum_and_maximum_are_inclusive(self):
        schema = {"minimum": 0, "maximum": 10}
        for ok in (0, 10, 5.5):
            with self.subTest(value=ok):
                self.assertEqual(validate(ok, schema), [])
        self.assertEqual(reasons(-1, schema), [("", "minimum", {"limit": 0})])  # gart: path ""
        self.assertEqual(reasons(10.5, schema), [("", "maximum", {"limit": 10})])  # gart: path ""

    def test_bounds_ignore_booleans(self):
        self.assertEqual(validate(True, {"minimum": 5}), [])


class Failures(unittest.TestCase):
    def test_every_failure_is_reported_in_a_stable_order(self):
        schema = {"required": ["a"], "properties": {"b": {"type": "string"}, "c": {"enum": [1]}},
                  "additionalProperties": False}
        # gart.diff E11: sorted by (path, code), not in traversal order; the extra property's error is at `/z`
        self.assertEqual([(f.path, f.code) for f in validate({"c": 2, "b": 1, "z": 0}, schema)],
                         [("", "required"), ("/b", "type"), ("/c", "enum"), ("/z", "additionalProperties")])

    def test_check_raises_with_every_failure_and_returns_a_valid_value(self):
        # gart: no `check()` raising with `.failures`: `validate` returns the list
        self.assertEqual(validate({"a": 1}, {"required": ["a"]}), [])
        failures = validate({}, {"required": ["a", "b"]})
        self.assertEqual([f.params["name"] for f in failures], ["a", "b"])  # gart: param `name`
        self.assertEqual(format_error(failures[0], "en"), '/: missing required property "a"')  # gart-H6

    def test_message_in_each_language(self):
        err = validate({}, {"required": ["a"]})[0]
        self.assertEqual(format_error(err, "en"), '/: missing required property "a"')
        self.assertEqual(format_error(err, "es"), "/: falta la propiedad obligatoria «a»")

    def test_every_keyword_has_a_text_in_every_language(self):
        from gart.schema import CODES
        for lang in ("es", "en"):
            for code in CODES:
                self.assertNotEqual(t("schema." + code, lang), "schema." + code, (lang, code))


class SchemaChecks(unittest.TestCase):
    def test_an_unsupported_keyword_fails_loudly_with_its_place(self):
        # gart: SchemaError wording `#/properties/a: unsupported keyword 'oneOf'`
        with self.assertRaisesRegex(SchemaError, "#/properties/a: unsupported keyword 'oneOf'"):
            validate({}, {"properties": {"a": {"oneOf": []}}})

    def test_annotations_are_ignored(self):
        self.assertEqual(validate(1, {"$schema": "x", "$id": "y", "title": "t", "description": "d",
                                      "$comment": "c"}), [])

    def test_malformed_values_are_rejected_with_the_reason(self):
        # gart: SchemaError wording of each reason
        cases = [({"type": "text"}, "unknown type"), ({"required": "a"}, "list of strings"),
                 ({"enum": []}, "non-empty list"), ({"pattern": "("}, "invalid pattern"),
                 ({"minLength": -1}, "non-negative integer"), ({"maxItems": True}, "non-negative integer"),
                 ({"minimum": "0"}, "finite number"), ({"items": []}, "schema must be an object"),
                 ({"properties": []}, "must be an object"), ({"additionalProperties": 1}, "schema must be an object")]
        for schema, reason in cases:
            with self.subTest(schema=schema):
                with self.assertRaisesRegex(SchemaError, reason):
                    check_schema(schema)

    def test_load_schema_checks_the_file_and_names_an_unknown_id(self):
        reg = clone_registry(self, "galivelop-client-catcher", "opportunity_intel/schemas")  # gart: the clone's Registry
        self.assertEqual(reg.schema("operation")["$id"], "operation")  # gart: Registry.schema
        with self.assertRaisesRegex(SchemaError, "unknown schema: 'nope'"):
            reg.schema("nope")  # gart: Registry.schema


class OperationContract(unittest.TestCase):
    """The validator applied to the first real contract: the catalog entry (D38)."""

    def test_a_registered_entry_is_valid(self):
        self.skipTest("oi: Catalog is not gart")

    def test_a_missing_language_is_named(self):
        self.skipTest("oi: Catalog is not gart")


if __name__ == "__main__":
    unittest.main()
