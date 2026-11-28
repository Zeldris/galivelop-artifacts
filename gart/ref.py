"""ArtifactRef (gart-H10): point at an artifact by its kind and `ContentHash`, and check that a ref still matches.

An artifact's kind is its top-level `schema` field (the one `Registry.validate` reads). A ref to a file that is not an
artifact carries only `hash`; compare it with `file_hash(path)`. `verify_ref` checks the kind only when the ref has one,
and returns one error per mismatch, each with its own code (invariant 10).
"""

from __future__ import annotations

import re
from typing import Any

from gart.canon import content_hash
from gart.kind_id import KindId
from gart.schema import ValidationError

# The codes `verify_ref` returns; the paths are JSON Pointers into the ref.
CODES = ("ref_invalid", "ref_kind", "ref_hash")
KIND_FIELD = "schema"
CONTENT_HASH = re.compile(r"sha256:[0-9a-f]{64}")  # the ContentHash of gart.common/0


def _is_ref(ref: Any) -> bool:
    """Whether `ref` has the shape of `gart.common/0#/$defs/ArtifactRef`."""
    return (
        isinstance(ref, dict)
        and set(ref) <= {"kind", "hash"}
        and isinstance(ref.get("hash"), str)
        and CONTENT_HASH.fullmatch(ref["hash"]) is not None
        and ("kind" not in ref or KindId.is_valid(ref["kind"]))
    )


def artifact_ref(artifact: Any) -> dict:
    """The `ArtifactRef` `{kind, hash}` of `artifact`; `ValueError` if its `schema` field is not a valid `KindId`."""
    if not isinstance(artifact, dict) or not isinstance(artifact.get(KIND_FIELD), str):
        raise ValueError(f"an artifact is an object with a string {KIND_FIELD!r} field")
    if not KindId.is_valid(artifact[KIND_FIELD]):
        raise ValueError(f"the {KIND_FIELD!r} field is not a valid KindId: {artifact[KIND_FIELD]!r}")
    return {"kind": artifact[KIND_FIELD], "hash": content_hash(artifact)}


def verify_ref(ref: Any, artifact: Any) -> list[ValidationError]:
    """Errors of `ref` against `artifact`: `ref_kind` at /kind, `ref_hash` at /hash, or `ref_invalid` for a ref
    that does not have the shape of `gart.common/0#/$defs/ArtifactRef` (extra keys, malformed hash or kind).

    Never raises for a mismatch; `CanonError` if `artifact` has no canonical form (and so no hash).
    """
    if not _is_ref(ref):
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
