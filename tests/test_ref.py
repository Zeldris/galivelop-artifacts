"""ArtifactRef (gart-H10): invariant 10, artifact_ref and the gart.common/0 shape of a ref."""

import unittest

from gart import CanonError, Registry, ValidationError, artifact_ref, content_hash, verify_ref
from gart.ref import CODES

PACK = {"schema": "gworld.pack/0", "name": "bosque", "items": [1, 2], "meta": {"at": "2026-11-28T10:00:00Z"}}
HASH = content_hash(PACK)
BAD_REFS = [
    None, [], "sha256:x", {}, {"kind": "gworld.pack/0"}, {"hash": 1}, {"kind": 1, "hash": HASH},
    {"kind": "gworld.pack/0", "hash": HASH, "extra": 1}, {"hash": "zzz"}, {"hash": HASH.upper()},
    {"hash": HASH + "\n"}, {"kind": "BAD", "hash": HASH}, {"kind": "gworld.pack/01", "hash": HASH},
]


class VerifyRefTests(unittest.TestCase):
    def test_matching_ref_has_no_errors(self):
        self.assertEqual(verify_ref(artifact_ref(PACK), PACK), [])

    def test_changed_hash_and_changed_kind_give_different_codes(self):
        ref = artifact_ref(PACK)
        edited = dict(PACK, name="desierto")
        got = verify_ref(ref, edited)
        self.assertEqual([(e.path, e.code) for e in got], [("/hash", "ref_hash")])
        self.assertEqual(got[0].params, {"expected": ref["hash"], "actual": content_hash(edited)})

        renamed = dict(ref, kind="gworld.map/0")
        got = verify_ref(renamed, PACK)
        self.assertEqual([(e.path, e.code) for e in got], [("/kind", "ref_kind")])
        self.assertEqual(got[0].params, {"expected": "gworld.map/0", "actual": "gworld.pack/0"})

    def test_kind_change_in_artifact_breaks_both(self):
        other = dict(PACK, schema="gworld.pack/1")
        got = verify_ref(artifact_ref(PACK), other)
        self.assertEqual([e.code for e in got], ["ref_hash", "ref_kind"])
        self.assertEqual(got, sorted(got, key=lambda e: (e.path, e.code)))

    def test_meta_does_not_break_a_ref(self):
        self.assertEqual(verify_ref(artifact_ref(PACK), dict(PACK, meta={"at": "otro"})), [])
        self.assertEqual(verify_ref(artifact_ref(PACK), {k: v for k, v in PACK.items() if k != "meta"}), [])

    def test_ref_without_kind_checks_only_the_hash(self):
        ref = {"hash": content_hash(PACK)}
        self.assertEqual(verify_ref(ref, PACK), [])
        self.assertEqual(verify_ref(ref, [1, 2]), [ValidationError("/hash", "ref_hash", {"expected": ref["hash"], "actual": content_hash([1, 2])})])

    def test_kind_ref_to_a_value_without_schema(self):
        got = verify_ref({"kind": "gworld.pack/0", "hash": content_hash([1])}, [1])
        self.assertEqual([(e.code, e.params["actual"]) for e in got], [("ref_kind", None)])

    def test_bad_refs_are_ref_invalid(self):
        for ref in BAD_REFS:
            with self.subTest(ref=ref):
                self.assertEqual([(e.path, e.code) for e in verify_ref(ref, PACK)], [("", "ref_invalid")])

    def test_ref_invalid_agrees_with_gart_common(self):
        reg = Registry()
        good = [artifact_ref(PACK), {"hash": HASH}, {"kind": "gworld.map/0", "hash": HASH}]
        for ref in good + BAD_REFS:
            with self.subTest(ref=ref):
                by_schema = reg.validate_schema(ref, {"$ref": "gart.common/0#/$defs/ArtifactRef"}) == []
                by_verify = [e.code for e in verify_ref(ref, PACK)] != ["ref_invalid"]
                self.assertEqual(by_schema, by_verify)

    def test_codes_are_declared(self):
        seen = {e.code for e in verify_ref(dict(artifact_ref(PACK), kind="xx.y/0"), dict(PACK, name="z"))}
        seen |= {e.code for e in verify_ref({}, PACK)}
        self.assertEqual(seen, set(CODES))

    def test_artifact_without_canonical_form_raises_canon_error(self):
        with self.assertRaises(CanonError) as ctx:
            verify_ref({"hash": content_hash(PACK)}, {"x": float("nan")})
        self.assertEqual(ctx.exception.code, "canon.nan")

class ArtifactRefTests(unittest.TestCase):
    def test_shape_matches_gart_common(self):
        ref = artifact_ref(PACK)
        self.assertEqual(sorted(ref), ["hash", "kind"])
        self.assertEqual(ref, {"kind": "gworld.pack/0", "hash": content_hash(PACK)})
        self.assertEqual(Registry().validate_schema(ref, {"$ref": "gart.common/0#/$defs/ArtifactRef"}), [])

    def test_not_an_artifact_says_why(self):
        for value in ([1], {"name": "x"}, {"schema": 1}):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "string 'schema' field"):
                    artifact_ref(value)
        with self.assertRaisesRegex(ValueError, "not a valid KindId: 'not a kind'"):
            artifact_ref({"schema": "not a kind"})


if __name__ == "__main__":
    unittest.main()
