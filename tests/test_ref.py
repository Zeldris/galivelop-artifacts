"""verify_ref and artifact_ref (gart-H10, invariant 10): each code is checked, not just non-emptiness."""

import unittest

import gart
from gart import artifact_ref, content_hash, verify_ref
from gart.schema import CODES

ART = {"kind": "gworld.pack/1", "name": "x", "meta": {"at": "now"}}


def codes(ref, art):
    return [e.code for e in verify_ref(ref, art)]


class VerifyRefTest(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(verify_ref(artifact_ref(ART), ART), [])

    def test_meta_does_not_change_ref(self):
        self.assertEqual(artifact_ref(ART), artifact_ref({**ART, "meta": {}}))

    def test_malformed_ref(self):
        h = content_hash(ART)
        for bad in (None, "x", [], {}, {"kind": "gworld.pack/1"}, {"hash": h},
                    {"kind": "gworld.pack/1", "hash": h, "x": 1},
                    {"kind": "Bad", "hash": h}, {"kind": 3, "hash": h},
                    {"kind": "gworld.pack/1", "hash": "sha256:abc"}, {"kind": "gworld.pack/1", "hash": None},
                    {"kind": "gworld.pack/1", "hash": h + "\n"}):
            self.assertEqual(codes(bad, ART), ["ref.malformed"], bad)

    def test_artifact_without_valid_kind(self):
        ref = {"kind": "gworld.pack/1", "hash": content_hash(ART)}
        for bad in (None, [], "s", {}, {"kind": 1}, {"kind": "nope"}, {"name": "x"}):
            self.assertEqual(codes(ref, bad), ["ref.artifact_kind"], bad)

    def test_kind_mismatch(self):
        art = {**ART, "kind": "gworld.pack/2"}
        got = verify_ref(artifact_ref(ART), art)
        self.assertEqual([(e.path, e.code) for e in got], [("/kind", "ref.kind_mismatch")])
        self.assertEqual(got[0].params, {"expected": "gworld.pack/1", "actual": "gworld.pack/2"})

    def test_hash_mismatch(self):
        ref = artifact_ref(ART)
        got = verify_ref(ref, {**ART, "name": "y"})
        self.assertEqual([(e.path, e.code) for e in got], [("/hash", "ref.hash_mismatch")])
        self.assertEqual(got[0].params["expected"], ref["hash"])

    def test_uncanonical_artifact_is_hash_mismatch_not_raise(self):
        ref = {"kind": "gworld.pack/1", "hash": "sha256:" + "0" * 64}
        self.assertEqual(codes(ref, {**ART, "n": float("nan")}), ["ref.hash_mismatch"])

    def test_codes_distinct_and_registered(self):
        all_codes = {"ref.malformed", "ref.artifact_kind", "ref.kind_mismatch", "ref.hash_mismatch"}
        self.assertEqual(len(all_codes), 4)
        self.assertTrue(all_codes <= set(CODES))

    def test_exported(self):
        self.assertIn("verify_ref", gart.__all__)
        self.assertIn("artifact_ref", gart.__all__)


class ArtifactRefTest(unittest.TestCase):
    def test_shape(self):
        self.assertEqual(artifact_ref(ART), {"kind": "gworld.pack/1", "hash": content_hash(ART)})

    def test_no_valid_kind_raises(self):
        for bad in (None, [], {}, {"kind": "nope"}, {"kind": 1}):
            with self.assertRaisesRegex(ValueError, "no valid `kind`"):
                artifact_ref(bad)


if __name__ == "__main__":
    unittest.main()
