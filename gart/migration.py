"""Migrations `/n` -> `/n+1`, chained and validated (DDD section 3 Migration context, invariant 3).

A migration is a pure function `fn(artifact) -> artifact` registered with `Registry.add_migration`. `migrate` walks
version by version and never returns a half-migrated artifact: any failure raises `MigrationError`.
"""

from __future__ import annotations

import copy
import json
from typing import TYPE_CHECKING, Any, Callable

from gart.kind_id import KindId, KindIdError
from gart.schema import SchemaError, ValidationError, _sort_key

if TYPE_CHECKING:
    from gart.registry import Registry

CODES = (
    "migration_missing",
    "migration_backwards",
    "migration_other_kind",
    "migration_input_invalid",
    "migration_output_invalid",
    "migration_impure",
    "migration_failed",
)


class MigrationError(Exception):
    """A migration that cannot be done. `source` and `target` are kind ids; `errors` hold the validation reasons."""

    def __init__(self, code: str, source: str, target: str, errors: list[ValidationError] | None = None, detail: str = "") -> None:
        assert code in CODES, code
        self.code = code
        self.source = source
        self.target = target
        self.errors = list(errors or [])
        message = f"{code}: {source} -> {target}"
        if detail:
            message += f": {detail}"
        elif self.errors:
            first = self.errors[0]
            message += f": {first.path or '/'} {first.code}"
        super().__init__(message)


def _strict(value: Any) -> str:
    # `1`, `1.0` and `True` dump differently, so they never compare equal here.
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def step(registry: Registry, artifact: Any, source: str, target: str, fn: Callable) -> Any:
    """Run one migration on a copy of `artifact` and check its purity and its output against `target`."""
    given = copy.deepcopy(artifact)
    snapshot = copy.deepcopy(artifact)
    try:
        output = fn(given)
    except Exception as exc:
        raise MigrationError("migration_failed", source, target, detail=f"{type(exc).__name__}: {exc}") from exc
    try:
        impure = _strict(given) != _strict(snapshot)
    except (TypeError, ValueError):
        impure = True
    if impure:
        raise MigrationError("migration_impure", source, target, detail="the function changed its argument")
    errors = list(registry.validate(output, target))
    # The target's own `const` already reports a wrong `schema` field; add the error only when it did not.
    if isinstance(output, dict) and output.get("schema") != target and not any(e.path == "/schema" for e in errors):
        errors.append(ValidationError("/schema", "const", {"expected": json.dumps(target)}))
    if errors:
        raise MigrationError("migration_output_invalid", source, target, sorted(errors, key=_sort_key))
    return output


def migrate(artifact: Any, to: str, registry: Registry) -> Any:
    """`artifact` brought to kind `to` (same kind, a later version), validated at every step. Never mutates it."""
    try:
        goal = KindId.parse(to)
    except KindIdError as exc:
        raise SchemaError(f"migrate: {exc}") from exc
    if to not in registry.kinds():
        raise SchemaError(f"migrate: unknown kind {to!r}")
    errors = registry.validate(artifact)
    if errors:
        current = artifact.get("schema") if isinstance(artifact, dict) else None
        raise MigrationError("migration_input_invalid", current if isinstance(current, str) else "", to, errors)
    source = artifact["schema"]
    here = KindId.parse(source)
    if (here.namespace, here.name) != (goal.namespace, goal.name):
        raise MigrationError("migration_other_kind", source, to)
    if here.version > goal.version:
        raise MigrationError("migration_backwards", source, to)
    result = copy.deepcopy(artifact)
    while here.version < goal.version:
        nxt = here.next()
        fn = registry.migration(str(here))
        if fn is None:
            raise MigrationError("migration_missing", str(here), str(nxt))
        result = step(registry, result, str(here), str(nxt), fn)
        here = nxt
    return result
