"""Canon (gart-H9): fixed vectors, rejections, invariants 9 and 14, determinism."""

import enum
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gart import CanonError, canonical_bytes, content_hash, file_hash, loads_strict
from gart.i18n import format_error

ROOT = Path(__file__).resolve().parent.parent
VECTORS = json.loads((ROOT / "tests" / "vectors" / "canon.json").read_text(encoding="utf-8"))


class VectorTests(unittest.TestCase):
    def test_bytes_and_hash(self):
        for case in VECTORS["cases"]:
            with self.subTest(case["name"]):
                data = canonical_bytes(loads_strict(case["input"]))
                self.assertEqual(data.hex(), case["hex"])
                self.assertEqual("sha256:" + hashlib.sha256(data).hexdigest(), case["hash"])
                self.assertEqual(content_hash(loads_strict(case["input"])), case["hash"])

    def test_rejects(self):
        reasons = {
            "canon.duplicate_key": "duplicate",
            "canon.nan": "NaN",
            "canon.infinity": "infinity",
            "canon.int_range": "outside",
            "canon.negative_zero": "negative zero",
            "canon.syntax": "invalid JSON",
            "canon.type": "surrogate",
        }
        for case in VECTORS["reject"]:
            with self.subTest(case["name"]):
                with self.assertRaises(CanonError) as cm:
                    loads_strict(case["input"])
                self.assertEqual(cm.exception.code, case["code"])
                self.assertIn(case.get("reason", reasons[case["code"]]).lower(), str(cm.exception).lower())

    def test_depth_and_path(self):
        with self.assertRaises(CanonError) as cm:
            loads_strict("[" * 100000 + "]" * 100000)
        self.assertEqual(cm.exception.code, "canon.depth")
        self.assertIn("nested too deeply", str(cm.exception))
        from gart.canon import MAX_DEPTH, canonical_bytes
        deepest = "[" * MAX_DEPTH + "]" * MAX_DEPTH
        self.assertEqual(canonical_bytes(loads_strict(deepest)), deepest.encode())
        for depth in (MAX_DEPTH + 1, 2000):
            with self.subTest(depth=depth):
                with self.assertRaises(CanonError) as cm:
                    loads_strict("[" * depth + "]" * depth)
                self.assertEqual(cm.exception.code, "canon.depth")
                self.assertIn("nested too deeply", str(cm.exception))
                value: list = []
                for _ in range(depth - 1):
                    value = [value]
                with self.assertRaises(CanonError) as cm:
                    canonical_bytes(value)
                self.assertEqual(cm.exception.code, "canon.depth")
                self.assertIn("nested too deeply", str(cm.exception))
        with self.assertRaises(CanonError) as cm:
            loads_strict('{"a":[0,"\\ud800"]}')
        self.assertEqual(cm.exception.code, "canon.type")
        self.assertEqual(cm.exception.path, "/a/1")
        self.assertIn("surrogate", str(cm.exception))
        with self.assertRaises(CanonError) as cm:
            loads_strict('{"a/b":{"\\udc00":1}}')
        self.assertEqual(cm.exception.path, "/a~1b")

    def test_depth_independent_of_stack(self):
        from gart.canon import MAX_DEPTH

        deepest = "[" * MAX_DEPTH + "]" * MAX_DEPTH
        value = loads_strict(deepest)
        limit = sys.getrecursionlimit()

        def descend(n, fn):
            return fn() if n == 0 else descend(n - 1, fn)

        try:
            sys.setrecursionlimit(1000)
            self.assertEqual(descend(700, lambda: canonical_bytes(value)), deepest.encode())
            self.assertEqual(descend(700, lambda: canonical_bytes(loads_strict(deepest))), deepest.encode())
            sys.setrecursionlimit(200)
            half = "[" * 150 + "]" * 150
            self.assertEqual(loads_strict(half), eval(half))
            self.assertEqual(sys.getrecursionlimit(), 200)
        finally:
            sys.setrecursionlimit(limit)

    def test_depth_scan_skips_strings(self):
        text = '["' + "[" * 1000 + '\\\"{",' + "[" * 10 + "]" * 10 + "]"
        self.assertEqual(loads_strict(text)[1], [[[[[[[[[[]]]]]]]]]])

    def test_depth_message_is_unified(self):
        from gart.canon import MAX_DEPTH

        cycle: list = []
        cycle.append(cycle)
        deep = "[" * (MAX_DEPTH + 1) + "]" * (MAX_DEPTH + 1)
        for call in (lambda: canonical_bytes(cycle), lambda: loads_strict(deep)):
            with self.assertRaises(CanonError) as cm:
                call()
            self.assertEqual(cm.exception.code, "canon.depth")
            self.assertIn(f"value nested too deeply (more than {MAX_DEPTH} levels)", str(cm.exception))
            self.assertNotIn("cyclic", str(cm.exception))

    def test_infinity_reason(self):
        for text in ("[Infinity]", "-Infinity", "1e400"):
            with self.assertRaises(CanonError) as cm:
                loads_strict(text)
            self.assertIn("infinity", str(cm.exception).lower())


class ValueTests(unittest.TestCase):
    def check(self, value, code, reason):
        with self.assertRaises(CanonError) as cm:
            canonical_bytes(value)
        self.assertEqual(cm.exception.code, code)
        self.assertIn(reason, str(cm.exception).lower())
        return cm.exception

    def test_numbers(self):
        self.check(float("nan"), "canon.nan", "nan")
        self.check(float("inf"), "canon.infinity", "infinity")
        self.check(float("-inf"), "canon.infinity", "infinity")
        self.check(-0.0, "canon.negative_zero", "negative zero")
        self.check(2**53, "canon.int_range", "integer outside")
        self.check(-(2**53), "canon.int_range", "integer outside")
        self.assertEqual(canonical_bytes(2**53 - 1), b"9007199254740991")

    def test_subclasses(self):
        class Num(enum.IntEnum):
            A = 7

        class Flt(float):
            def __repr__(self):
                return "Flt!"

        class Big(enum.IntEnum):
            B = 2**60

        self.assertEqual(canonical_bytes([Num.A, Flt(1.5), Flt(2.0)]), b"[7,1.5,2]")
        self.check([Big.B], "canon.int_range", "integer outside")
        self.check(Flt(1e20), "canon.int_range", "number outside")

    def test_cyclic_is_depth(self):
        cycle = []
        cycle.append(cycle)
        err = self.check(cycle, "canon.depth", "nested too deeply (more than 256 levels)")
        self.assertEqual(err.path, "/0" * 256)

    def test_bool_is_bool(self):
        self.assertEqual(canonical_bytes([True, False, 1, 0]), b"[true,false,1,0]")

    def test_types(self):
        self.check({1: "a"}, "canon.type", "key")
        self.check({"a": {1, 2}}, "canon.type", "not a json type")
        self.check(b"x", "canon.type", "not a json type")
        self.check("\ud800", "canon.type", "surrogate")

    def test_dict_subclass_is_read_as_stored(self):
        class Lying(dict):
            def __getitem__(self, key):
                return "other"

            def __iter__(self):
                return iter(["zzz"])

            def items(self):
                return [("zzz", 0)]

        self.assertEqual(canonical_bytes([Lying(b=2, a=1)]), b'[{"a":1,"b":2}]')
        self.assertEqual(content_hash(Lying(a=1, meta=2)), content_hash({"a": 1}))

    def test_str_subclass_keys_are_plain_str(self):
        class Lying(str):
            __hash__ = str.__hash__

            def __str__(self):
                return "other"

            def __ne__(self, other):
                return True

            def encode(self, *args):
                return b"\xff" if self == "a" else b"\x00"

        self.assertEqual(canonical_bytes({Lying("b"): 2, Lying("a"): 1}), b'{"a":1,"b":2}')
        self.assertEqual(content_hash({"a": 1, Lying("meta"): 2}), content_hash({"a": 1}))

    def test_str_subclass_keys_equal_as_str_are_duplicates(self):
        class Distinct(str):
            __hash__ = object.__hash__

            def __eq__(self, other):
                return self is other

        for name in ("a", "meta"):
            value = {Distinct(name): 1, Distinct(name): 2}
            for call, obj, path in (
                (canonical_bytes, value, ""),
                (canonical_bytes, [{"x": value}], "/0/x"),
                (content_hash, value, ""),
            ):
                with self.subTest(name=name, call=call.__name__, path=path):
                    with self.assertRaises(CanonError) as cm:
                        call(obj)
                    self.assertEqual(cm.exception.code, "canon.duplicate_key")
                    self.assertEqual(cm.exception.path, path)
                    self.assertEqual(cm.exception.params, {"key": name})
                    self.assertIs(type(cm.exception.params["key"]), str)

    def test_huge_integer(self):
        huge = 10**5000
        shown = f"<{huge.bit_length()} bits>"
        for value, text in ((huge, shown), (-huge, "-" + shown)):
            for call in (canonical_bytes, content_hash):
                with self.subTest(sign=text[0], call=call.__name__):
                    with self.assertRaises(CanonError) as cm:
                        call({"a": value})
                    self.assertEqual(cm.exception.code, "canon.int_range")
                    self.assertEqual(cm.exception.path, "/a")
                    self.assertEqual(cm.exception.params, {"value": text})
                    self.assertIn(f"integer outside +-(2^53-1): {text}", str(cm.exception))
                    self.assertIn(text, format_error(cm.exception, "es"))

    def test_huge_integer_key(self):
        huge = 10**5000
        for key, text in ((huge, f"<{huge.bit_length()} bits>"), ((huge,), "<tuple>")):
            with self.subTest(text=text):
                err = self.check({key: 1}, "canon.type", "object key is not a string")
                self.assertIn(text, str(err))
                self.assertIn(text, format_error(err, "es"))

    def test_path_in_message(self):
        err = self.check({"a": [1, {"b/c": 2**60}]}, "canon.int_range", "/a/1/b~1c")
        self.assertEqual(err.path, "/a/1/b~1c")

    def test_float_integral(self):
        self.assertEqual(canonical_bytes(1.0), b"1")
        self.assertEqual(canonical_bytes([1e15, 1e-7, 0.5]), b"[1000000000000000,1e-7,0.5]")

    def test_big_float_rejected_on_write(self):
        err = self.check(1e20, "canon.int_range", "number outside")
        self.assertIn("1e+20", err.args[0])
        self.assertEqual(canonical_bytes(9007199254740991.0), b"9007199254740991")

    def test_round_trip(self):
        for case in VECTORS["cases"]:
            with self.subTest(case["name"]):
                first = canonical_bytes(loads_strict(case["input"]))
                again = canonical_bytes(loads_strict(first.decode("utf-8")))
                self.assertEqual(first, again)


class HashTests(unittest.TestCase):
    base = {"kind": "a.b/1", "x": 1, "meta": {"date": "2026-01-01"}}

    def test_meta_ignored(self):
        other = dict(self.base, meta={"date": "2030-05-05", "host": "m"})
        self.assertEqual(content_hash(self.base), content_hash(other))
        self.assertEqual(content_hash(self.base), content_hash({"kind": "a.b/1", "x": 1}))

    def test_other_field_counts(self):
        self.assertNotEqual(content_hash(self.base), content_hash(dict(self.base, x=2)))

    def test_nested_meta_counts(self):
        a = {"x": {"meta": 1}}
        b = {"x": {"meta": 2}}
        self.assertNotEqual(content_hash(a), content_hash(b))

    def test_non_dict(self):
        data = canonical_bytes([1])
        self.assertEqual(content_hash([1]), "sha256:" + hashlib.sha256(data).hexdigest())

    def test_file_hash(self):
        payload = b"\r\n raw bytes \x00" * 200000
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f.bin"
            path.write_bytes(payload)
            self.assertEqual(file_hash(path), "sha256:" + hashlib.sha256(payload).hexdigest())
            self.assertEqual(file_hash(str(path)), file_hash(path))


class DuplicateSurrogateKeyTests(unittest.TestCase):
    def test_error_params_are_encodable(self):
        class K(str):
            __hash__ = object.__hash__

            def __eq__(self, other):
                return self is other

        cases = {
            "loads_strict": lambda: loads_strict('{"\\ud800":1,"\\ud800":2}'),
            "canonical_bytes": lambda: canonical_bytes({K("\ud800"): 1, K("\ud800"): 2}),
        }
        for name, call in cases.items():
            with self.subTest(name):
                with self.assertRaises(CanonError) as cm:
                    call()
                self.assertEqual(cm.exception.code, "canon.type")
                self.assertIn("surrogate", str(cm.exception))
                str(cm.exception.params).encode("utf-8")


class DeterminismTests(unittest.TestCase):
    def test_hash_seeds(self):
        code = (
            "import sys; from gart import canonical_bytes, loads_strict;"
            "v = loads_strict(sys.argv[1]); sys.stdout.write(canonical_bytes(v).hex())"
        )
        text = VECTORS["cases"][0]["input"]
        results = set()
        for seed in range(20):
            env = dict(os.environ, PYTHONHASHSEED=str(seed), PYTHONPATH=str(ROOT))
            proc = subprocess.run(
                [sys.executable, "-c", code, text], env=env, capture_output=True, text=True, check=True
            )
            results.add(proc.stdout)
        self.assertEqual(results, {VECTORS["cases"][0]["hex"]})


if __name__ == "__main__":
    unittest.main()
