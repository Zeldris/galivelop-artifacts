"""migrate, Migrations and check_migrations (gart-H5, DDD invariant 3)."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from gart import MigrationError, Migrations, SchemaError, check_migrations, migrate
from gart.kind_id import KindId
from gart.migrate import MIGRATE_CODES
from gart.registry import Registry


def order(version, required, examples=None):
    schema = {
        "$id": f"shop.order/{version}",
        "type": "object",
        "required": ["kind", *required],
        "properties": {"kind": {"const": f"shop.order/{version}"}},
    }
    if examples is not None:
        schema["examples"] = examples
    return schema


def up1(a):
    a["kind"] = "shop.order/2"
    a["total"] = a.pop("price")
    return a


def up2(a):
    a["kind"] = "shop.order/3"
    a["currency"] = "EUR"
    return a


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def put(self, name, schema):
        (self.dir / f"{name}.schema.json").write_text(json.dumps(schema), encoding="utf-8")

    def chain(self):
        self.put("order1", order(1, ["price"]))
        self.put("order2", order(2, ["total"]))
        self.put("order3", order(3, ["total", "currency"]))
        return Registry(self.dir)

    def fails(self, code, step, *args):
        with self.assertRaises(MigrationError) as cm:
            migrate(*args)
        self.assertEqual((cm.exception.code, cm.exception.step), (code, step))
        return cm.exception


class MigrationsTableTest(unittest.TestCase):
    def test_get_and_kinds_sorted(self):
        m = Migrations({"shop.order/2": up2, "shop.order/1": up1})
        self.assertEqual(m.kinds(), ["shop.order/1", "shop.order/2"])
        self.assertIs(m.get("shop.order/1"), up1)
        self.assertIsNone(m.get("shop.order/3"))

    def test_bad_key(self):
        with self.assertRaisesRegex(ValueError, "nope"):
            Migrations({"nope": up1})

    def test_not_callable(self):
        with self.assertRaisesRegex(ValueError, r"shop\.order/1"):
            Migrations({"shop.order/1": 3})

    def test_codes_listed(self):
        self.assertEqual(len(MIGRATE_CODES), 7)


class MigrateTest(Base):
    def test_chain_1_to_3(self):
        r = self.chain()
        m = Migrations({"shop.order/1": up1, "shop.order/2": up2})
        out = migrate({"kind": "shop.order/1", "price": 5}, "shop.order/3", r, m)
        self.assertEqual(out, {"kind": "shop.order/3", "total": 5, "currency": "EUR"})

    def test_one_step(self):
        r = self.chain()
        m = Migrations({"shop.order/1": up1})
        out = migrate({"kind": "shop.order/1", "price": 5}, "shop.order/2", r, m)
        self.assertEqual(out["kind"], "shop.order/2")

    def test_same_kind_is_deep_copy(self):
        r = self.chain()
        art = {"kind": "shop.order/1", "price": [1]}
        out = migrate(art, "shop.order/1", r, Migrations({}))
        self.assertEqual(out, art)
        out["price"].append(2)
        self.assertEqual(art["price"], [1])

    def test_input_not_mutated(self):
        r = self.chain()
        art = {"kind": "shop.order/1", "price": 5}
        before = copy.deepcopy(art)
        migrate(art, "shop.order/3", r, Migrations({"shop.order/1": up1, "shop.order/2": up2}))
        self.assertEqual(art, before)

    def test_input_invalid_no_kind(self):
        r = self.chain()
        for bad in ({"price": 1}, {"kind": "x"}, [1], "s", None):
            with self.subTest(bad=bad):
                e = self.fails("migrate.input_invalid", None, bad, "shop.order/2", r, Migrations({}))
                self.assertEqual(e.errors, [])

    def test_input_invalid_schema(self):
        r = self.chain()
        e = self.fails("migrate.input_invalid", None, {"kind": "shop.order/1"}, "shop.order/2", r, Migrations({}))
        self.assertTrue(e.errors)

    def test_target_not_kind_id(self):
        r = self.chain()
        self.fails("migrate.target", None, {"kind": "shop.order/1", "price": 1}, "zzz", r, Migrations({}))

    def test_target_other_name(self):
        r = self.chain()
        self.fails("migrate.target", None, {"kind": "shop.order/1", "price": 1}, "shop.cart/2", r, Migrations({}))

    def test_backward(self):
        r = self.chain()
        self.fails("migrate.backward", None, {"kind": "shop.order/2", "total": 1}, "shop.order/1", r, Migrations({}))

    def test_missing(self):
        r = self.chain()
        self.fails(
            "migrate.missing", "shop.order/2", {"kind": "shop.order/1", "price": 1}, "shop.order/3", r,
            Migrations({"shop.order/1": up1}),
        )

    def test_failed_keeps_cause(self):
        r = self.chain()

        def boom(a):
            raise KeyError("x")

        e = self.fails(
            "migrate.failed", "shop.order/1", {"kind": "shop.order/1", "price": 1}, "shop.order/2", r,
            Migrations({"shop.order/1": boom}),
        )
        self.assertIsInstance(e.__cause__, KeyError)

    def test_kind_wrong_or_not_object(self):
        r = self.chain()
        art = {"kind": "shop.order/1", "price": 1}
        for out in ({"kind": "shop.order/3", "total": 1}, [1], {"total": 1}):
            with self.subTest(out=out):
                self.fails("migrate.kind", "shop.order/1", art, "shop.order/2", r, Migrations({"shop.order/1": lambda a, o=out: o}))

    def test_output_invalid_at_second_step(self):
        r = self.chain()

        def bad2(a):
            a["kind"] = "shop.order/3"
            return a

        e = self.fails(
            "migrate.output_invalid", "shop.order/2", {"kind": "shop.order/1", "price": 1}, "shop.order/3", r,
            Migrations({"shop.order/1": up1, "shop.order/2": bad2}),
        )
        self.assertTrue(e.errors)

    def test_target_as_kind_id(self):
        r = self.chain()
        out = migrate({"kind": "shop.order/1", "price": 5}, KindId.parse("shop.order/2"), r, Migrations({"shop.order/1": up1}))
        self.assertEqual(out["kind"], "shop.order/2")

    def test_missing_schema_is_schema_error(self):
        r = self.chain()
        with self.assertRaisesRegex(SchemaError, "unknown schema: 'shop.order/9'"):
            migrate({"kind": "shop.order/9", "price": 1}, "shop.order/9", r, Migrations({}))
        (self.dir / "order2.schema.json").unlink()
        with self.assertRaisesRegex(SchemaError, "unknown schema: 'shop.order/2'"):
            migrate({"kind": "shop.order/1", "price": 1}, "shop.order/2", Registry(self.dir), Migrations({"shop.order/1": up1}))


class CheckMigrationsTest(Base):
    def problems(self, registry, table):
        with self.assertRaises(SchemaError) as cm:
            check_migrations(registry, Migrations(table))
        return str(cm.exception).split("\n")

    def test_ok(self):
        check_migrations(self.chain(), Migrations({"shop.order/1": up1, "shop.order/2": up2}))

    def test_missing_migration(self):
        self.assertEqual(
            self.problems(self.chain(), {"shop.order/1": up1}), ["shop.order/2: no migration to shop.order/3"]
        )

    def test_zero_to_one_required(self):
        self.put("a", order(0, []))
        self.put("b", order(1, []))
        self.assertEqual(self.problems(Registry(self.dir), {}), ["shop.order/0: no migration to shop.order/1"])

    def test_origin_not_in_registry(self):
        self.put("b", order(1, []))
        self.assertEqual(
            self.problems(Registry(self.dir), {"shop.cart/1": up1}),
            ["shop.cart/1: migration from a kind that is not in the registry"],
        )

    def test_target_not_in_registry(self):
        self.put("b", order(1, []))
        self.assertEqual(
            self.problems(Registry(self.dir), {"shop.order/1": up1}),
            ["shop.order/1: migration to shop.order/2, which is not in the registry"],
        )

    def test_examples_that_do_not_migrate(self):
        self.put("order1", order(1, ["price"], [{"kind": "shop.order/1", "price": 1}, {"kind": "shop.order/1", "price": 2}]))
        self.put("order2", order(2, ["total"]))

        def picky(a):
            if a["price"] == 2:
                raise ValueError("no")
            return up1(a)

        self.assertEqual(
            self.problems(Registry(self.dir), {"shop.order/1": picky}),
            ["shop.order/1: examples/1 does not migrate to shop.order/2: migrate.failed (step shop.order/1)"],
        )

    def test_example_invalid_for_its_schema(self):
        self.put("order1", order(1, ["price"], [{"kind": "shop.order/1"}]))
        self.put("order2", order(2, ["total"]))
        self.assertEqual(
            self.problems(Registry(self.dir), {"shop.order/1": up1}),
            ["shop.order/1: examples/0 does not migrate to shop.order/2: migrate.input_invalid (step None) at '': required"],
        )

    def test_example_with_other_kind(self):
        self.put("order1", order(1, ["price"], [{"kind": "shop.order/2"}, "text"]))
        self.put("order2", order(2, ["total"]))

        def boom(a):
            raise ValueError("no")

        self.assertEqual(
            self.problems(Registry(self.dir), {"shop.order/1": boom}),
            [
                "shop.order/1: examples/0 has kind 'shop.order/2', not shop.order/1",
                "shop.order/1: examples/1 has kind None, not shop.order/1",
            ],
        )

    def test_output_invalid_line_has_first_error(self):
        self.put("order1", order(1, ["price"], [{"kind": "shop.order/1", "price": 1}]))
        self.put("order2", order(2, ["total"]))

        def bad(a):
            a["kind"] = "shop.order/2"
            return a

        self.assertEqual(
            self.problems(Registry(self.dir), {"shop.order/1": bad}),
            ["shop.order/1: examples/0 does not migrate to shop.order/2: migrate.output_invalid "
             "(step shop.order/1) at '': required"],
        )

    def test_unreadable_schema_is_reported(self):
        self.put("order1", order(1, []))
        (self.dir / "broken.schema.json").write_text("{nope", encoding="utf-8")
        self.assertEqual(
            self.problems(Registry(self.dir), {}), ["broken.schema.json: cannot read the schema"]
        )

    def test_version_gap(self):
        self.put("a", order(1, []))
        self.put("c", order(3, []))
        self.assertEqual(
            self.problems(Registry(self.dir), {}), ["shop.order/3: no shop.order/2 in the registry"]
        )

    def test_history_starting_higher_is_not_a_gap(self):
        self.put("b", order(2, []))
        self.put("c", order(3, []))
        check_migrations(Registry(self.dir), Migrations({"shop.order/2": up2}))

    def test_order_is_stable(self):
        self.put("a", order(1, []))
        self.put("b", order(2, []))
        self.put("c", order(3, []))
        lines = self.problems(Registry(self.dir), {"shop.zzz/1": up1, "shop.aaa/1": up1})
        self.assertEqual(
            lines,
            [
                "shop.aaa/1: migration from a kind that is not in the registry",
                "shop.order/1: no migration to shop.order/2",
                "shop.order/2: no migration to shop.order/3",
                "shop.zzz/1: migration from a kind that is not in the registry",
            ],
        )


class RegistryKindsTest(Base):
    def test_kinds_sorted(self):
        self.put("x", {"type": "object"})
        self.put("b", order(2, []))
        self.put("a", order(10, []))
        self.assertEqual(Registry(self.dir).kinds(), ["shop.order/10", "shop.order/2"])


class RegistryUnreadableTest(Base):
    def test_unreadable_sorted(self):
        self.put("a", order(1, []))
        (self.dir / "z.schema.json").write_text("{", encoding="utf-8")
        (self.dir / "b.schema.json").write_text("[1,", encoding="utf-8")
        self.assertEqual(Registry(self.dir).unreadable(), ["b.schema.json", "z.schema.json"])
        self.assertEqual(Registry(self.dir).kinds(), ["shop.order/1"])
