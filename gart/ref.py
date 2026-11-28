"""ArtifactRef (gart-H10): point at an artifact by its kind and `ContentHash`, and check that a ref still matches.

An artifact's kind is its top-level `schema` field (the one `Registry.validate` reads). A ref to a file that is not an
artifact carries only `hash`; compare it with `file_hash(path)`. `verify_ref` checks the kind only when the ref has one,
and returns one error per mismatch, each with its own code (invariant 10).
"""

from __future__ import annotations

from typing import Any

from gart.canon import content_hash
from gart.schema import ValidationError

# The codes `verify_ref` returns; the paths are JSON Pointers into the ref.
CODES = ("ref_invalid", "ref_kind", "ref_hash")
KIND_FIELD = "schema"


def artifact_ref(artifact: Any) -> dict:
    """The `ArtifactRef` `{kind, hash}` of `artifact`; `ValueError` if it has no string `schema` field."""
    if not isinstance(artifact, dict) or not isinstance(artifact.get(KIND_FIELD), str):
        raise ValueError(f"an artifact is an object with a string {KIND_FIELD!r} field")
    return {"kind": artifact[KIND_FIELD], "hash": content_hash(artifact)}


def verify_ref(ref: Any, artifact: Any) -> list[ValidationError]:
    """Errors of `ref` against `artifact`: `ref_kind` at /kind, `ref_hash` at /hash, or `ref_invalid` for a bad ref.

    Never raises for a mismatch; `CanonError` if `artifact` has no canonical form (and so no hash).
    """
    if not isinstance(ref, dict) or not isinstance(ref.get("hash"), str) or not isinstance(ref.get("kind", ""), str):
        return [ValidationError("", "ref_invalid", {})]
    errors = []  # in path order, as invariant 7 asks: /hash before /kind
    actual = content_hash(artifact)
    if actual != ref["hash"]:
        errors.append(ValidationError("/hash", "ref_hash", {"expected": ref["hash"], "actual": actual}))
    if "kind" in ref:
        kind = artifact.get(KIND_FIELD) if isinstance(artifact, dict) else None
        if kind != ref["kind"]:
            errors.append(ValidationError("/kind", "ref_kind", {"expected": ref["kind"], "actual": kind}))
    return errors
