"""The JSON Schema subset validator: one test per keyword, with the `code` and `path` of each error."""

import unittest

from gart import SchemaError, ValidationError, check_schema, validate
from gart.schema import ANNOTATIONS, CODES, VALIDATING


def errs(instance, schema):
    return [(e.path, e.code) for e in validate(instance, schema)]


class TypeTests(unittest.TestCase):
    def test_each_type_accepts_and_rejects(self):
        cases = {
            "object": ({}, [1]), "array": ([], {}), "string": ("a", 1), "integer": (3, "3"),
            "number": (1.5, "1.5"), "boolean": (True, 0), "null": (None, 0),
        }
        for name, (good, bad) in cases.items():
            with self.subTest(type=name):
                self.assertEqual(validate(good, {"type": name}), [])
                self.assertEqual(validate(bad, {"type": name}),
                                 [ValidationError("", "type", {"expected": name})])

    def test_type_list(self):
        sch = {"type": ["string", "null"]}
        self.assertEqual(validate(None, sch), [])
        self.assertEqual(validate("a", sch), [])
        self.assertEqual(validate(1, sch), [ValidationError("", "type", {"expected": "string/null"})])

    def test_bool_is_not_integer_or_number(self):
        for name in ("integer", "number"):
            self.assertEqual(errs(True, {"type": name}), [("", "type")])
        self.assertEqual(errs(1, {"type": "boolean"}), [("", "type")])

    def test_whole_float_is_integer(self):
        self.assertEqual(validate(1.0, {"type": "integer"}), [])
        self.assertEqual(errs(1.5, {"type": "integer"}), [("", "type")])

    def test_int_is_number(self):
        self.assertEqual(validate(2, {"type": "number"}), [])

    def test_inf_and_nan_are_not_numbers(self):
        for value in (float("inf"), float("-inf"), float("nan")):
            for name in ("number", "integer"):
                with self.subTest(value=value, type=name):
                    self.assertEqual(errs(value, {"type": name}), [("", "type")])

    def test_unknown_type_is_a_schema_error(self):
        with self.assertRaisesRegex(SchemaError, "unknown type 'text'"):
            check_schema({"type": "text"})
        with self.assertRaisesRegex(SchemaError, "unknown type 5"):
            check_schema({"type": [5]})


class ObjectKeywordTests(unittest.TestCase):
    def test_properties_with_nested_path(self):
        sch = {"properties": {"a": {"properties": {"b": {"type": "integer"}}}}}
        self.assertEqual(validate({"a": {"b": 1}}, sch), [])
        self.assertEqual(validate({"a": {"b": "x"}}, sch),
                         [ValidationError("/a/b", "type", {"expected": "integer"})])

    def test_required(self):
        sch = {"required": ["a", "b"]}
        self.assertEqual(validate({"a": 1, "b": 2}, sch), [])
        self.assertEqual(validate({"a": 1}, sch), [ValidationError("", "required", {"name": "b"})])

    def test_additional_properties_false(self):
        sch = {"properties": {"a": {}}, "additionalProperties": False}
        self.assertEqual(validate({"a": 1}, sch), [])
        self.assertEqual(validate({"a": 1, "z": 2}, sch),
                         [ValidationError("/z", "additionalProperties", {"name": "z"})])

    def test_additional_properties_schema(self):
        sch = {"properties": {"a": {}}, "additionalProperties": {"type": "integer"}}
        self.assertEqual(validate({"a": "free", "z": 2}, sch), [])
        self.assertEqual(validate({"z": "x"}, sch), [ValidationError("/z", "type", {"expected": "integer"})])

    def test_additional_properties_true(self):
        self.assertEqual(validate({"z": 1}, {"additionalProperties": True}), [])

    def test_property_names(self):
        sch = {"propertyNames": {"pattern": "^[a-z]+$"}}
        self.assertEqual(validate({"abc": 1}, sch), [])
        self.assertEqual(validate({"Bad": 1}, sch),
                         [ValidationError("/Bad", "propertyNames", {"name": "Bad", "reason": "pattern", "detail": {"pattern": "^[a-z]+$"}})])

    def test_min_properties(self):
        sch = {"minProperties": 2}
        self.assertEqual(validate({"a": 1, "b": 2}, sch), [])
        self.assertEqual(validate({"a": 1}, sch), [ValidationError("", "minProperties", {"limit": 2})])

    def test_keywords_ignore_other_types(self):
        self.assertEqual(validate("x", {"required": ["a"], "minProperties": 3, "minItems": 3}), [])

    def test_pointer_escapes(self):
        sch = {"properties": {"a/b": {"type": "integer"}, "c~d": {"type": "integer"}}}
        self.assertEqual(errs({"a/b": "x", "c~d": "y"}, sch), [("/a~1b", "type"), ("/c~0d", "type")])


class CombinatorTests(unittest.TestCase):
    def test_all_of_collects_every_failure(self):
        sch = {"allOf": [{"required": ["a"]}, {"required": ["b"]}, {"properties": {"c": {"type": "string"}}}]}
        self.assertEqual(validate({"a": 1, "b": 1}, sch), [])
        self.assertEqual(
            validate({"c": 1}, sch),
            [ValidationError("", "required", {"name": "a"}), ValidationError("", "required", {"name": "b"}),
             ValidationError("/c", "type", {"expected": "string"})],
        )

    def test_if_then_else(self):
        sch = {"if": {"required": ["t"], "properties": {"t": {"const": "a"}}},
               "then": {"required": ["x"]}, "else": {"required": ["y"]}}
        self.assertEqual(errs({"t": "a", "x": 1}, sch), [])
        self.assertEqual(errs({"t": "a"}, sch), [("", "required")])
        self.assertEqual(validate({"t": "b"}, sch), [ValidationError("", "required", {"name": "y"})])
        self.assertEqual(errs({"t": "b", "y": 1}, sch), [])

    def test_if_without_branches_and_probe_errors_are_not_reported(self):
        self.assertEqual(errs({"t": 1}, {"if": {"required": ["z"]}}), [])
        self.assertEqual(errs({}, {"if": {"required": ["z"]}, "then": {"required": ["q"]}}), [])

    def test_if_then_else_reports_the_nested_path(self):
        sch = {"properties": {"o": {"if": {"properties": {"k": {"const": 1}}, "required": ["k"]},
                                    "then": {"properties": {"v": {"type": "string"}}},
                                    "else": {"properties": {"v": {"type": "integer"}}}}}}
        self.assertEqual(errs({"o": {"k": 1, "v": 5}}, sch), [("/o/v", "type")])
        self.assertEqual(errs({"o": {"k": 2, "v": "s"}}, sch), [("/o/v", "type")])
        self.assertEqual(errs({"o": {"k": 2, "v": 5}}, sch), [])

    def test_then_and_else_without_if_are_checked_but_ignored(self):
        sch = {"then": {"required": ["a"]}, "else": False}
        check_schema(sch)
        self.assertEqual(errs({}, sch), [])
        with self.assertRaisesRegex(SchemaError, r"#/then: unsupported keyword 'format'"):
            check_schema({"then": {"format": "x"}})

    def test_malformed_combinators_name_the_keyword(self):
        cases = [({"allOf": {}}, "#/allOf: must be a non-empty list of schemas"),
                 ({"allOf": []}, "#/allOf: must be a non-empty list of schemas"),
                 ({"allOf": [{}, 3]}, "#/allOf/1: schema must be an object"),
                 ({"if": 3}, "#/if: schema must be an object"),
                 ({"else": "x"}, "#/else: schema must be an object"),
                 ({"properties": {"a": {"allOf": [{"type": "nope"}]}}}, "#/properties/a/allOf/0: unknown type")]
        for sch, msg in cases:
            with self.subTest(sch=sch):
                with self.assertRaisesRegex(SchemaError, msg):
                    check_schema(sch)


class PropertyCountAndDependencyTests(unittest.TestCase):
    def test_max_properties(self):
        sch = {"maxProperties": 1}
        self.assertEqual(validate({"a": 1}, sch), [])
        self.assertEqual(validate({}, sch), [])
        self.assertEqual(validate({"a": 1, "b": 2}, sch), [ValidationError("", "maxProperties", {"limit": 1})])
        self.assertEqual(validate([1, 2], sch), [])  # only objects count

    def test_dependent_required(self):
        sch = {"dependentRequired": {"b": ["a", "c"]}}
        self.assertEqual(validate({}, sch), [])
        self.assertEqual(validate({"a": 1}, sch), [])
        self.assertEqual(validate({"a": 1, "b": 2, "c": 3}, sch), [])
        self.assertEqual(
            validate({"b": 2, "c": 3}, sch),
            [ValidationError("", "dependentRequired", {"name": "a", "trigger": "b"})],
        )
        self.assertEqual(errs({"b": 1}, sch), [("", "dependentRequired")] * 2)
        self.assertEqual(validate("b", sch), [])

    def test_dependent_required_nested_path(self):
        sch = {"properties": {"o": {"dependentRequired": {"x": ["y"]}}}}
        self.assertEqual(errs({"o": {"x": 1}}, sch), [("/o", "dependentRequired")])

    def test_malformed_values_name_the_keyword(self):
        cases = [({"maxProperties": -1}, "#/maxProperties: must be a non-negative integer"),
                 ({"maxProperties": "2"}, "#/maxProperties: must be a non-negative integer"),
                 ({"maxProperties": True}, "#/maxProperties: must be a non-negative integer"),
                 ({"dependentRequired": ["a"]}, "#/dependentRequired: must be an object mapping"),
                 ({"dependentRequired": {"x": "y"}}, "#/dependentRequired/x: must be a list of strings"),
                 ({"dependentRequired": {"x": [1]}}, "#/dependentRequired/x: must be a list of strings")]
        for sch, msg in cases:
            with self.subTest(sch=sch):
                with self.assertRaisesRegex(SchemaError, msg):
                    check_schema(sch)

    def test_new_codes_are_listed(self):
        self.assertIn("maxProperties", CODES)
        self.assertIn("dependentRequired", CODES)


class ArrayKeywordTests(unittest.TestCase):
    def test_items(self):
        sch = {"items": {"type": "integer"}}
        self.assertEqual(validate([1, 2], sch), [])
        self.assertEqual(validate([1, "x"], sch), [ValidationError("/1", "type", {"expected": "integer"})])

    def test_items_path_is_nested(self):
        sch = {"items": {"properties": {"id": {"type": "integer"}}}}
        self.assertEqual(errs([{"id": 1}, {"id": "x"}], sch), [("/1/id", "type")])

    def test_min_items(self):
        self.assertEqual(validate([1], {"minItems": 1}), [])
        self.assertEqual(validate([], {"minItems": 1}), [ValidationError("", "minItems", {"limit": 1})])

    def test_max_items(self):
        self.assertEqual(validate([1], {"maxItems": 1}), [])
        self.assertEqual(validate([1, 2], {"maxItems": 1}), [ValidationError("", "maxItems", {"limit": 1})])


class ScalarKeywordTests(unittest.TestCase):
    def test_enum(self):
        sch = {"enum": ["a", 2, None]}
        for ok in ("a", 2, 2.0, None):
            self.assertEqual(validate(ok, sch), [])
        self.assertEqual(validate("b", sch), [ValidationError("", "enum", {"allowed": '"a", 2, null'})])

    def test_enum_and_const_do_not_equate_bool_and_number(self):
        self.assertEqual(errs(True, {"enum": [1]}), [("", "enum")])
        self.assertEqual(errs(0, {"enum": [False]}), [("", "enum")])
        self.assertEqual(errs(1, {"const": True}), [("", "const")])

    def test_enum_compares_containers_deeply(self):
        self.assertEqual(validate({"a": [1.0]}, {"enum": [{"a": [1]}]}), [])
        self.assertEqual(errs({"a": [True]}, {"enum": [{"a": [1]}]}), [("", "enum")])

    def test_const(self):
        self.assertEqual(validate("x", {"const": "x"}), [])
        self.assertEqual(validate("y", {"const": "x"}), [ValidationError("", "const", {"expected": '"x"'})])

    def test_pattern_uses_search(self):
        self.assertEqual(validate("xxabcxx", {"pattern": "abc"}), [])
        self.assertEqual(validate("xyz", {"pattern": "abc"}), [ValidationError("", "pattern", {"pattern": "abc"})])

    def test_pattern_dollar_does_not_match_before_trailing_newline(self):
        sch = {"pattern": "^[a-z]+$"}
        self.assertEqual(validate("abc", sch), [])
        self.assertEqual(errs("abc\n", sch), [("", "pattern")])
        self.assertEqual(validate("a$", {"pattern": "^a[$]$"}), [])
        self.assertEqual(validate("a$", {"pattern": "^a\\$$"}), [])

    def test_pattern_is_ascii(self):
        self.assertEqual(errs("١", {"pattern": "^\\d$"}), [("", "pattern")])
        self.assertEqual(validate("1", {"pattern": "^\\d$"}), [])

    def test_min_length(self):
        self.assertEqual(validate("ab", {"minLength": 2}), [])
        self.assertEqual(validate("a", {"minLength": 2}), [ValidationError("", "minLength", {"limit": 2})])

    def test_max_length(self):
        self.assertEqual(validate("ab", {"maxLength": 2}), [])
        self.assertEqual(validate("abc", {"maxLength": 2}), [ValidationError("", "maxLength", {"limit": 2})])

    def test_minimum(self):
        self.assertEqual(validate(5, {"minimum": 5}), [])
        self.assertEqual(validate(4.5, {"minimum": 5}), [ValidationError("", "minimum", {"limit": 5})])

    def test_maximum(self):
        self.assertEqual(validate(5, {"maximum": 5}), [])
        self.assertEqual(validate(6, {"maximum": 5}), [ValidationError("", "maximum", {"limit": 5})])

    def test_bounds_ignore_bool(self):
        self.assertEqual(validate(True, {"minimum": 5}), [])

    def test_boolean_schemas(self):
        self.assertEqual(validate(1, True), [])
        self.assertEqual(validate(1, False), [ValidationError("", "false", {})])
        self.assertEqual(errs({"a": 1}, {"properties": {"a": False}}), [("/a", "false")])


class RefTests(unittest.TestCase):
    def test_ref_into_defs(self):
        sch = {"$defs": {"n": {"type": "integer"}}, "properties": {"a": {"$ref": "#/$defs/n"}}}
        self.assertEqual(validate({"a": 1}, sch), [])
        self.assertEqual(validate({"a": "x"}, sch), [ValidationError("/a", "type", {"expected": "integer"})])

    def test_defs_alone_validate_nothing(self):
        self.assertEqual(validate(1, {"$defs": {"n": {"type": "string"}}}), [])

    def test_defs_are_checked(self):
        with self.assertRaisesRegex(SchemaError, r"#/\$defs/n: unsupported keyword 'format'"):
            check_schema({"$defs": {"n": {"format": "x"}}})

    def test_ref_to_root(self):
        sch = {"type": "object", "properties": {"child": {"$ref": "#"}}}
        self.assertEqual(errs({"child": {"child": 1}}, sch), [("/child/child", "type")])

    def test_self_reference_is_a_schema_error_not_recursion(self):
        with self.assertRaisesRegex(SchemaError, "cyclic reference"):
            validate(1, {"$ref": "#"})
        with self.assertRaisesRegex(SchemaError, "cyclic reference"):
            check_schema({"$defs": {"a": {"$ref": "#/$defs/b"}, "b": {"$ref": "#/$defs/a"}},
                          "$ref": "#/$defs/a"})

    def test_ref_must_be_local(self):
        for ref in ("other.schema.json", "other.schema.json#/a", "http://x/y#/a"):
            with self.subTest(ref=ref):
                with self.assertRaisesRegex(SchemaError, "is not local"):
                    check_schema({"$ref": ref})

    def test_unresolved_ref(self):
        with self.assertRaisesRegex(SchemaError, "unresolved reference '#/\\$defs/nope'"):
            check_schema({"$ref": "#/$defs/nope"})

    def test_ref_fragment_must_be_a_pointer(self):
        with self.assertRaisesRegex(SchemaError, "fragment must be a JSON pointer"):
            check_schema({"$ref": "#defs"})

    def test_ref_must_be_a_string(self):
        with self.assertRaisesRegex(SchemaError, "reference must be a string"):
            check_schema({"$ref": 3})


class RefTargetTests(unittest.TestCase):
    def test_ref_target_must_be_a_schema(self):
        sch = {"$ref": "#/properties/x/minLength", "properties": {"x": {"minLength": 3}}}
        with self.assertRaisesRegex(SchemaError, "does not point to a schema"):
            validate(1, sch)

    def test_ref_target_is_checked(self):
        with self.assertRaisesRegex(SchemaError, "unknown type 'bogus'"):
            validate(1, {"$ref": "#/const", "const": {"type": "bogus"}})

    def test_ref_that_is_not_hashable_is_a_schema_error(self):
        with self.assertRaisesRegex(SchemaError, "reference must be a string"):
            check_schema({"$ref": {}})
        with self.assertRaisesRegex(SchemaError, "reference must be a string"):
            check_schema({"$defs": {"a": {"$ref": {}}}, "$ref": "#/$defs/a"})

    def test_ref_back_to_an_ancestor_terminates(self):
        sch = {"properties": {"a": {"$ref": "#"}}}
        check_schema(sch)
        self.assertEqual(errs({"a": {"a": {}}}, sch), [])


class SchemaCheckTests(unittest.TestCase):
    def test_every_annotation_is_accepted_and_ignored(self):
        for key in sorted(ANNOTATIONS):
            with self.subTest(key=key):
                sch = {key: "anything", "type": "integer"}
                check_schema(sch)
                self.assertEqual(validate(1, sch), [])
                self.assertEqual(errs("x", sch), [("", "type")])

    def test_unknown_keyword_is_rejected_naming_it(self):
        for key in ("format", "oneOf", "not", "anyOf"):
            with self.subTest(key=key):
                with self.assertRaisesRegex(SchemaError, f"unsupported keyword '{key}'"):
                    check_schema({key: {}})

    def test_unknown_keyword_names_its_path(self):
        with self.assertRaisesRegex(SchemaError, r"#/properties/a/items: unsupported keyword 'format'"):
            check_schema({"properties": {"a": {"items": {"format": "x"}}}})

    def test_validate_checks_the_schema_first(self):
        with self.assertRaisesRegex(SchemaError, "unsupported keyword 'format'"):
            validate("x", {"format": "email"})

    def test_empty_enum_is_rejected(self):
        with self.assertRaisesRegex(SchemaError, "#/enum: must be a non-empty list"):
            check_schema({"enum": []})
        with self.assertRaisesRegex(SchemaError, "#/enum: must be a non-empty list"):
            check_schema({"enum": "ab"})

    def test_invalid_pattern(self):
        with self.assertRaisesRegex(SchemaError, "invalid pattern '\\('"):
            check_schema({"pattern": "("})

    def test_malformed_values_name_their_path(self):
        cases = [
            ({"properties": []}, "#/properties: must be an object"),
            ({"$defs": 1}, r"#/\$defs: must be an object"),
            ({"required": "a"}, "#/required: must be a list of strings"),
            ({"required": [1]}, "#/required: must be a list of strings"),
            ({"minLength": -1}, "#/minLength: must be a non-negative integer"),
            ({"maxItems": True}, "#/maxItems: must be a non-negative integer"),
            ({"minimum": "1"}, "#/minimum: must be a finite number"),
            ({"maximum": float("nan")}, "#/maximum: must be a finite number"),
            ({"items": 5}, "#/items: schema must be an object"),
            ({"type": []}, "#/type: must not be an empty list"),
        ]
        for schema, message in cases:
            with self.subTest(schema=schema):
                with self.assertRaisesRegex(SchemaError, message):
                    check_schema(schema)

    def test_schema_must_be_an_object_or_bool(self):
        with self.assertRaisesRegex(SchemaError, "schema must be an object"):
            check_schema([])

    def test_keyword_sets(self):
        self.assertEqual(len(VALIDATING), 24)
        self.assertFalse(VALIDATING & ANNOTATIONS)


class OrderAndShapeTests(unittest.TestCase):
    SCHEMA = {
        "properties": {"b": {"type": "integer"}, "a": {"type": "integer"}, "c": {"type": "integer"}},
        "additionalProperties": False,
    }

    def test_errors_do_not_depend_on_insertion_order(self):
        one = validate({"c": "x", "a": "x", "b": "x", "z": 1, "y": 1}, self.SCHEMA)
        two = validate({"y": 1, "z": 1, "b": "x", "a": "x", "c": "x"}, self.SCHEMA)
        self.assertEqual(one, two)
        self.assertEqual([e.path for e in one], ["/a", "/b", "/c", "/y", "/z"])

    def test_property_names_errors_are_sorted(self):
        sch = {"propertyNames": {"pattern": "^[a-z]+$"}}
        self.assertEqual(errs({"B": 1, "A": 1}, sch), [("/A", "propertyNames"), ("/B", "propertyNames")])

    def test_many_errors_at_once(self):
        sch = {"type": "object", "required": ["a"],
               "properties": {"n": {"type": "integer", "minimum": 3}}}
        self.assertEqual(errs({"n": 1}, sch), [("", "required"), ("/n", "minimum")])

    def test_root_path_is_empty_and_an_empty_key_is_slash(self):
        self.assertEqual(validate(1, {"type": "string"})[0].path, "")
        self.assertEqual(errs({"": 1}, {"properties": {"": {"type": "string"}}}), [("/", "type")])

    def test_errors_are_sorted_by_path_then_code(self):
        self.assertEqual(errs({}, {"required": ["a"], "minProperties": 1}),
                         [("", "minProperties"), ("", "required")])
        sch = {"propertyNames": {"maxLength": 0}, "properties": {"a": {"type": "integer"}}}
        self.assertEqual(errs({"a": "x", "b": 1}, sch),
                         [("/a", "propertyNames"), ("/a", "type"), ("/b", "propertyNames")])

    def test_property_names_error_keeps_the_real_cause(self):
        got = validate({"ab": 1}, {"propertyNames": {"maxLength": 1}})
        self.assertEqual(got, [ValidationError("/ab", "propertyNames",
                                               {"name": "ab", "reason": "maxLength", "detail": {"limit": 1}})])

    def test_huge_numbers_do_not_overflow(self):
        self.assertEqual(validate(1, {"minimum": 10**400}), [ValidationError("", "minimum", {"limit": 10**400})])
        self.assertEqual(validate(1, {"maximum": -(10**400)}), [ValidationError("", "maximum", {"limit": -(10**400)})])
        with self.assertRaisesRegex(SchemaError, "must be a finite number"):
            check_schema({"minimum": float("inf")})

    def test_every_code_is_listed(self):
        sch = {"type": "object", "required": ["r"], "minProperties": 9, "propertyNames": {"pattern": "^q$"},
               "properties": {"p": {"enum": [1], "const": 2, "pattern": "x", "minLength": 9, "maxLength": 0,
                                    "minimum": 9, "maximum": 0, "items": {}, "type": ["string", "null"]},
                              "f": False, "l": {"minItems": 3, "maxItems": 0}, "t": {"type": "null"}},
               "additionalProperties": False}
        got = validate({"p": "ab", "f": 1, "l": [1], "t": 1, "zz": 1}, sch)
        self.assertTrue({e.code for e in got} <= set(CODES))
        self.assertTrue({"required", "minProperties", "propertyNames", "false", "minItems", "type",
                         "additionalProperties", "pattern", "minLength"} <= {e.code for e in got})


class SweepH13Tests(unittest.TestCase):
    """gart-H13: the seven minor findings left in gart/schema.py."""

    def test_1_depth_is_an_error_not_recursion(self):
        from gart.canon import MAX_DEPTH
        deep = cur = []
        for _ in range(MAX_DEPTH + 40):
            nxt = []
            cur.append(nxt)
            cur = nxt
        self.assertEqual(len(validate(deep, {})), 1)
        e = validate(deep, {})[0]
        self.assertEqual((e.code, e.params), ("depth", {"limit": MAX_DEPTH}))
        self.assertEqual(e.path.count("/"), MAX_DEPTH)
        ok = cur = []
        for _ in range(MAX_DEPTH - 1):
            nxt = []
            cur.append(nxt)
            cur = nxt
        self.assertEqual(validate(ok, {}), [])

    def test_2_ecma_dot(self):
        from gart.schema import _compile
        rx = _compile(r"^a.b$")
        self.assertTrue(rx.search("axb"))
        for bad in ("a\nb", "a\rb", "a\u2028b", "a\u2029b"):
            self.assertFalse(rx.search(bad), repr(bad))
        self.assertTrue(_compile(r"^[.]$").search("."))  # in a class, a dot is a dot
        self.assertFalse(_compile(r"^[.]$").search("x"))
        self.assertTrue(_compile(r"^a\.b$").search("a.b"))
        self.assertFalse(_compile(r"^a\.b$").search("axb"))

    def test_2_ecma_whitespace(self):
        from gart.schema import _compile
        self.assertTrue(_compile(r"^\s$").search("\ufeff"))
        self.assertTrue(_compile(r"^\s$").search("\u00a0"))
        self.assertFalse(_compile(r"^\S$").search("\ufeff"))
        self.assertTrue(_compile(r"^\S$").search("a"))
        self.assertTrue(_compile(r"^[\s]$").search("\u3000"))
        self.assertTrue(_compile(r"^[\S]$").search("a"))
        self.assertFalse(_compile(r"^[\S]$").search("\u3000"))
        self.assertTrue(_compile(r"^\\s$").search("\\s"))  # an escaped backslash then `s`
        self.assertFalse(_compile(r"^\\s$").search(" "))

    def test_2_ecma_empty_and_negated_empty_class(self):
        from gart.schema import _compile
        self.assertFalse(_compile(r"[]").search("]"))
        self.assertFalse(_compile(r"[]").search(""))
        self.assertFalse(_compile(r"^[]x$").search("x"))
        self.assertTrue(_compile(r"^[^]$").search("\n"))
        self.assertTrue(_compile(r"^[^]$").search("\u2028"))
        self.assertFalse(_compile(r"^[^]$").search(""))
        self.assertTrue(_compile(r"^[^]]$").search("a]"))  # in ECMA-262 `[^]` ends at the first `]`: any char, then `]`
        self.assertFalse(_compile(r"^[^]]$").search("a"))

    def test_3_non_finite_numbers_pass_no_numeric_keyword(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=bad):
                for sch in ({"minimum": 0}, {"maximum": 5}, {}, {"properties": {}}):
                    self.assertEqual(validate(bad, sch), [ValidationError("", "type", {"expected": "finite number"})])
                self.assertEqual(errs({"a": [bad]}, {"properties": {"a": {"items": {"minimum": 0}}}}), [("/a/0", "type")])

    def test_4_required_by_ref_and_sibling_is_reported_once(self):
        sch = {"$defs": {"r": {"required": ["a"]}}, "$ref": "#/$defs/r", "required": ["a", "b"]}
        self.assertEqual(validate({}, sch), [ValidationError("", "required", {"name": "a"}),
                                             ValidationError("", "required", {"name": "b"})])
        self.assertEqual(len(validate({}, {"required": ["a"], "allOf": [{"required": ["a"]}]})), 1)
        self.assertEqual(len(validate({}, {"required": ["a"], "allOf": [{"required": ["b"]}]})), 2)

    def test_5_ref_cycles_through_same_instance_applicators(self):
        cases = [
            {"if": {"type": "string"}, "then": {"$ref": "#"}},
            {"if": {"type": "string"}, "else": {"$ref": "#"}},
            {"if": {"$ref": "#"}},
            {"allOf": [{"$ref": "#"}]},
            {"$defs": {"a": {"allOf": [{"$ref": "#/$defs/a"}]}}, "$ref": "#/$defs/a"},
            {"properties": {"p": {"allOf": [{"$ref": "#/properties/p"}]}}},
            {"$defs": {"a": {"then": {"$ref": "#/$defs/b"}, "if": True}, "b": {"allOf": [{"$ref": "#/$defs/a"}]}}, "$ref": "#/$defs/a"},
        ]
        for sch in cases:
            with self.subTest(sch=sch):
                with self.assertRaisesRegex(SchemaError, "cyclic reference"):
                    check_schema(sch)
                with self.assertRaisesRegex(SchemaError, "cyclic reference"):
                    validate("x", sch)

    def test_5_recursion_through_data_is_not_a_cycle(self):
        tree = {"$defs": {"n": {"type": "object", "properties": {"k": {"type": "array", "items": {"$ref": "#/$defs/n"}}},
                                "allOf": [{"if": {"required": ["k"]}, "then": {"required": ["k"]}}]}}, "$ref": "#/$defs/n"}
        check_schema(tree)
        diamond = {"$defs": {"a": {"type": "object"}}, "allOf": [{"$ref": "#/$defs/a"}, {"$ref": "#/$defs/a"}]}
        check_schema(diamond)

    def test_5_the_real_schemas_still_check(self):
        import json
        from pathlib import Path
        from gart.registry import Registry
        folder = Path(__file__).resolve().parent.parent / "gart" / "schemas"
        reg = Registry(folder)
        for f in sorted(folder.glob("*.schema.json")):
            with self.subTest(schema=f.name):
                check_schema(json.loads(f.read_text(encoding="utf-8")), reg)

    def test_6_dependent_required_rejects_repeated_names(self):
        with self.assertRaisesRegex(SchemaError, "#/dependentRequired/x: names must not repeat"):
            check_schema({"dependentRequired": {"x": ["a", "a"]}})
        check_schema({"dependentRequired": {"x": ["a", "b"]}})

    def test_7_dependent_required_shape_error_names_the_bad_entry(self):
        with self.assertRaisesRegex(SchemaError, "#/dependentRequired/bad: must be a list of strings"):
            check_schema({"dependentRequired": {"ok": ["a"], "bad": "y"}})


    def test_8_dedupe_is_not_only_adjacent(self):
        sch = {"$defs": {"r": {"required": ["a", "b"]}}, "$ref": "#/$defs/r", "required": ["b", "a"]}
        self.assertEqual(validate({}, sch), [ValidationError("", "required", {"name": "a"}),
                                             ValidationError("", "required", {"name": "b"})])
        got = validate(2, {"allOf": [{"const": 1}, {"const": True}, {"const": 1}]})
        self.assertEqual([e.params for e in got], [{"expected": "1"}, {"expected": "true"}])

    def test_9_nested_calls_are_bounded_not_recursion(self):
        sch = {"$defs": {"n": {"allOf": [{"if": True, "then": {"items": {"$ref": "#/$defs/n"}}}]}}, "$ref": "#/$defs/n"}
        for levels, codes in ((255, {"depth"}), (150, set())):
            inst = []
            for _ in range(levels):
                inst = [inst]
            got = validate(inst, sch)  # without the bound this raised RecursionError
            self.assertEqual({e.code for e in got}, codes, levels)
            self.assertTrue(all(e.params == {"limit": 256} for e in got))

    def test_10_non_finite_anywhere_in_the_instance(self):
        nan = float("nan")
        for inst, sch, path in (({"x": nan}, {}, "/x"), ([nan], {}, "/0"), (nan, True, ""),
                                ({"x": nan}, {"properties": {"x": True}}, "/x")):
            with self.subTest(inst=repr(inst)):
                self.assertEqual(validate(inst, sch), [ValidationError(path, "type", {"expected": "finite number"})])

    def test_11_non_finite_is_reported_once_not_with_type_too(self):
        self.assertEqual(validate(float("nan"), {"allOf": [{"type": "number"}]}),
                         [ValidationError("", "type", {"expected": "finite number"})])

    def test_12_then_else_without_if_are_ignored(self):
        check_schema({"then": {"$ref": "#"}})
        check_schema({"else": {"$ref": "#"}})
        self.assertEqual(validate(1, {"then": False}), [])
        with self.assertRaisesRegex(SchemaError, "cyclic reference"):
            check_schema({"if": True, "then": {"$ref": "#"}})


if __name__ == "__main__":
    unittest.main()
