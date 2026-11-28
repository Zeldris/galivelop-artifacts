"""Migrations `/n` -> `/n+1` (gart-H5): chained, validated, pure (DDD section 3 Migration context, invariant 3)."""

import copy
import unittest

from gart import MigrationError, Registry, SchemaError, migrate
from gart.migration import CODES
from tests.test_registry import Folder


def kind_schema(kind, props, **extra):
    return {
        "title": kind,
        "type": "object",
        "required": ["schema", *props],
        "properties": {"schema": {"const": kind}, **{k: {"type": t} for k, t in props.items()}},
        **extra,
    }


def v1(**extra):
    return {"schema": "oi.thing/1", "a": 1, **extra}


def to2(artifact):
    return {"schema": "oi.thing/2", "b": artifact["a"] + 1}


def to3(artifact):
    return {"schema": "oi.thing/3", "c": str(artifact["b"])}


class Base(unittest.TestCase):
    def registry(self, versions=(1, 2, 3), **examples):
        f = Folder(self)
        shapes = {1: {"a": "integer"}, 2: {"b": "integer"}, 3: {"c": "string"}}
        for n in versions:
            kind = f"oi.thing/{n}"
            extra = {"examples": examples[f"v{n}"]} if f"v{n}" in examples else {}
            f.put(f"oi.thing/{n}.json", kind_schema(kind, shapes[n], **extra))
        reg = Registry()
        reg.pin(f.path)
        return reg.load(f.path, owner="oi")

    def full(self):
        return self.registry().add_migration("oi.thing/1", to2, samples=[v1()]).add_migration(
            "oi.thing/2", to3, samples=[{"schema": "oi.thing/2", "b": 5}]
        )

    def assertMigrationError(self, code, source, target, fn):
        with self.assertRaises(MigrationError) as ctx:
            fn()
        exc = ctx.exception
        self.assertEqual((exc.code, exc.source, exc.target), (code, source, target))
        self.assertIn(code, str(exc))
        return exc


class MigrateTest(Base):
    def test_chain_two_steps(self):
        reg = self.full()
        self.assertEqual(migrate(v1(a=4), "oi.thing/3", reg), {"schema": "oi.thing/3", "c": "5"})

    def test_single_step(self):
        self.assertEqual(migrate(v1(), "oi.thing/2", self.full()), {"schema": "oi.thing/2", "b": 2})

    def test_same_kind_is_equal_copy(self):
        reg, art = self.full(), v1()
        out = migrate(art, "oi.thing/1", reg)
        self.assertEqual(out, art)
        self.assertIsNot(out, art)

    def test_input_not_mutated(self):
        reg, art = self.full(), v1()
        before = copy.deepcopy(art)
        migrate(art, "oi.thing/3", reg)
        self.assertEqual(art, before)

    def test_codes_list(self):
        self.assertEqual(len(CODES), 7)

    def test_unknown_target_is_schema_error(self):
        reg = self.full()
        for to in ("oi.thing/9", "nonsense", 5):
            with self.subTest(to=to), self.assertRaises(SchemaError):
                migrate(v1(), to, reg)

    def test_input_invalid_reports_reason(self):
        exc = self.assertMigrationError("migration_input_invalid", "oi.thing/1", "oi.thing/2", lambda: migrate({"schema": "oi.thing/1", "a": "x"}, "oi.thing/2", self.full()))
        self.assertEqual([(e.path, e.code) for e in exc.errors], [("/a", "type")])

    def test_input_invalid_without_schema_field(self):
        exc = self.assertMigrationError("migration_input_invalid", "", "oi.thing/2", lambda: migrate([], "oi.thing/2", self.full()))
        self.assertEqual([(e.path, e.code) for e in exc.errors], [("", "required")])

    def test_other_kind(self):
        f = Folder(self)
        f.put("oi.other/1.json", kind_schema("oi.other/1", {}))
        reg = self.full()
        reg.pin(f.path)
        reg.load(f.path, owner="oi")
        self.assertMigrationError("migration_other_kind", "oi.thing/1", "oi.other/1", lambda: migrate(v1(), "oi.other/1", reg))

    def test_backwards(self):
        art = {"schema": "oi.thing/2", "b": 1}
        self.assertMigrationError("migration_backwards", "oi.thing/2", "oi.thing/1", lambda: migrate(art, "oi.thing/1", self.full()))

    def test_missing_step(self):
        reg = self.registry().add_migration("oi.thing/1", to2, samples=[v1()])
        self.assertMigrationError("migration_missing", "oi.thing/2", "oi.thing/3", lambda: migrate(v1(), "oi.thing/3", reg))

    def test_output_invalid_reports_reason(self):
        reg = self.full()
        reg._migrations["oi.thing/1"] = lambda a: {"schema": "oi.thing/2", "b": "no"}
        exc = self.assertMigrationError("migration_output_invalid", "oi.thing/1", "oi.thing/2", lambda: migrate(v1(), "oi.thing/2", reg))
        self.assertEqual([(e.path, e.code) for e in exc.errors], [("/b", "type")])

    def test_output_wrong_schema_field(self):
        reg = self.registry()
        # `oi.thing/2` here does not constrain `schema`, so only the migration check can catch it
        f = Folder(self)
        f.put("oi.loose/1.json", {"title": "oi.loose/1", "type": "object"})
        f.put("oi.loose/2.json", {"title": "oi.loose/2", "type": "object"})
        reg.pin(f.path)
        reg.load(f.path, owner="oi")
        art = {"schema": "oi.loose/1"}
        with self.assertRaises(SchemaError):  # the sample is accepted by the schema but the migration output is not
            reg.add_migration("oi.loose/1", lambda a: {"schema": "oi.loose/1"}, samples=[art])
        reg._migrations["oi.loose/1"] = lambda a: {"schema": "oi.loose/1"}
        exc = self.assertMigrationError("migration_output_invalid", "oi.loose/1", "oi.loose/2", lambda: migrate(art, "oi.loose/2", reg))
        self.assertEqual([(e.path, e.code, e.params) for e in exc.errors], [("/schema", "const", {"expected": '"oi.loose/2"'})])

    def test_output_wrong_schema_field_with_const_reported_once(self):
        reg = self.full()
        reg._migrations["oi.thing/1"] = lambda a: {"schema": "oi.thing/1", "b": 1}
        exc = self.assertMigrationError("migration_output_invalid", "oi.thing/1", "oi.thing/2", lambda: migrate(v1(), "oi.thing/2", reg))
        found = [(e.path, e.code, e.params) for e in exc.errors if e.path == "/schema"]
        self.assertEqual(found, [("/schema", "const", {"expected": '"oi.thing/2"'})])

    def test_output_not_a_dict(self):
        reg = self.full()
        reg._migrations["oi.thing/1"] = lambda a: [1]
        exc = self.assertMigrationError("migration_output_invalid", "oi.thing/1", "oi.thing/2", lambda: migrate(v1(), "oi.thing/2", reg))
        self.assertEqual([(e.path, e.code) for e in exc.errors], [("", "type")])

    def test_impure(self):
        reg = self.full()

        def dirty(a):
            a["a"] = 99
            return to2({"a": 1})

        reg._migrations["oi.thing/1"] = dirty
        self.assertMigrationError("migration_impure", "oi.thing/1", "oi.thing/2", lambda: migrate(v1(), "oi.thing/2", reg))

    def test_impure_strict_number_types(self):
        reg = self.full()

        def dirty(a):
            a["a"] = float(a["a"])  # 1 -> 1.0 is equal in Python but not in JSON text
            return to2({"a": 1})

        reg._migrations["oi.thing/1"] = dirty
        self.assertMigrationError("migration_impure", "oi.thing/1", "oi.thing/2", lambda: migrate(v1(), "oi.thing/2", reg))

    def test_failed_is_chained(self):
        reg = self.full()

        def boom(a):
            raise KeyError("x")

        reg._migrations["oi.thing/1"] = boom
        exc = self.assertMigrationError("migration_failed", "oi.thing/1", "oi.thing/2", lambda: migrate(v1(), "oi.thing/2", reg))
        self.assertIsInstance(exc.__cause__, KeyError)

    def test_second_step_failure_names_that_step(self):
        reg = self.full()
        reg._migrations["oi.thing/2"] = lambda a: {"schema": "oi.thing/3", "c": 1}
        self.assertMigrationError("migration_output_invalid", "oi.thing/2", "oi.thing/3", lambda: migrate(v1(), "oi.thing/3", reg))


class AddMigrationTest(Base):
    def assertRejected(self, reason, reg, source, fn=to2, **kwargs):
        with self.assertRaises(SchemaError) as ctx:
            reg.add_migration(source, fn, **kwargs)
        self.assertRegex(str(ctx.exception), reason)
        self.assertIsNone(reg.migration(source) if isinstance(source, str) else None)

    def test_registers_and_returns_self(self):
        reg = self.registry()
        self.assertIs(reg.add_migration("oi.thing/1", to2, samples=[v1()]), reg)
        self.assertIs(reg.migration("oi.thing/1"), to2)

    def test_unknown_source(self):
        self.assertRejected("unknown source kind 'oi.nope/1'", self.registry(), "oi.nope/1", samples=[v1()])
        self.assertRejected("unknown source kind 'bad'", self.registry(), "bad", samples=[v1()])

    def test_next_not_loaded(self):
        self.assertRejected(r"next version oi\.thing/3 is not loaded", self.registry((1, 2)), "oi.thing/2", samples=[{"schema": "oi.thing/2", "b": 1}])

    def test_not_callable(self):
        self.assertRejected("not callable", self.registry(), "oi.thing/1", fn=5, samples=[v1()])

    def test_duplicate(self):
        reg = self.registry().add_migration("oi.thing/1", to2, samples=[v1()])
        with self.assertRaisesRegex(SchemaError, "already registered"):
            reg.add_migration("oi.thing/1", to2, samples=[v1()])

    def test_no_examples(self):
        self.assertRejected("pass samples=", self.registry(), "oi.thing/1")

    def test_invalid_example(self):
        self.assertRejected(r"example 1 is invalid: /a type", self.registry(), "oi.thing/1", samples=[v1(), {"schema": "oi.thing/1", "a": "x"}])

    def test_example_of_another_kind(self):
        self.assertRejected("example 0 is not an artifact of oi.thing/1", self.registry(), "oi.thing/1", samples=[{"schema": "oi.thing/2", "b": 1}])

    def test_example_migration_output_invalid(self):
        reg = self.registry()
        self.assertRejected(r"example 1 failed \(migration_output_invalid\)", reg, "oi.thing/1", fn=lambda a: {"schema": "oi.thing/2", "b": "x"} if a["a"] > 1 else to2(a), samples=[v1(), v1(a=2)])
        self.assertIsNone(reg.migration("oi.thing/1"))

    def test_example_migration_raises(self):
        self.assertRejected(r"example 0 failed \(migration_failed\)", self.registry(), "oi.thing/1", fn=lambda a: 1 / 0, samples=[v1()])

    def test_schema_examples_used_without_samples(self):
        reg = self.registry(v1=[v1(), v1(a=7)])
        reg.add_migration("oi.thing/1", to2)
        self.assertIsNotNone(reg.migration("oi.thing/1"))

    def test_schema_examples_come_before_samples(self):
        reg = self.registry(v1=[v1()])
        self.assertRejected("example 1 is invalid", reg, "oi.thing/1", samples=[{"schema": "oi.thing/1", "a": "x"}])


class CheckMigrationsTest(Base):
    def test_lists_missing_not_zero_to_one(self):
        f = Folder(self)
        f.put("oi.zero/0.json", kind_schema("oi.zero/0", {}))
        f.put("oi.zero/1.json", kind_schema("oi.zero/1", {}))
        reg = self.registry()
        reg.pin(f.path)
        reg.load(f.path, owner="oi")
        self.assertEqual(reg.check_migrations("oi"), [("oi.thing/1", "oi.thing/2"), ("oi.thing/2", "oi.thing/3")])

    def test_empty_after_registering(self):
        self.assertEqual(self.full().check_migrations("oi"), [])

    def test_partial(self):
        reg = self.registry().add_migration("oi.thing/1", to2, samples=[v1()])
        self.assertEqual(reg.check_migrations("oi"), [("oi.thing/2", "oi.thing/3")])

    def test_prev_not_loaded(self):
        self.assertEqual(self.registry((2, 3)).check_migrations("oi"), [("oi.thing/1", "oi.thing/2"), ("oi.thing/2", "oi.thing/3")])

    def test_foreign_not_reported_and_own_is(self):
        f = Folder(self)
        f.put("oi.alien/1.json", kind_schema("oi.alien/1", {}))
        f.put("oi.alien/2.json", kind_schema("oi.alien/2", {}))
        reg = self.registry()
        reg.pin(f.path)
        reg.load(f.path, foreign=True)
        self.assertEqual(reg.check_migrations("oi"), [("oi.thing/1", "oi.thing/2"), ("oi.thing/2", "oi.thing/3")])

    def test_gart_kinds_not_reported_for_other_owner(self):
        reg = self.registry()
        self.assertTrue(all(not p.startswith("gart.") and not k.startswith("gart.") for p, k in reg.check_migrations("oi")))

    def test_unknown_owner(self):
        with self.assertRaisesRegex(SchemaError, "'nope'"):
            self.registry().check_migrations("nope")


class InvariantThreeTest(Base):
    def test_examples_migrated_validate_against_next(self):
        examples = [v1(), v1(a=10), v1(a=-3)]
        reg = self.registry(v1=examples).add_migration("oi.thing/1", to2)
        for example in examples:
            self.assertEqual(reg.validate(migrate(example, "oi.thing/2", reg)), [])


if __name__ == "__main__":
    unittest.main()
