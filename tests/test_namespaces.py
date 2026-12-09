"""gart/namespaces.json, `Registry(owner=...)`, `--owner` and docs/namespaces.md (gart-H11 step 1, invariant 12)."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import gart
from gart.cli import main
from gart.registry import Registry
from gart.schema import SchemaError, validate

SRC = Path(gart.__file__).parent
ROOT = SRC.parent
SCRIPT = ROOT / "scripts" / "namespaces_page.py"
NAMESPACES = ["gart", "gdev", "gforge", "gimg", "gmod", "grun", "gve", "gvoice", "gvsd", "gworld", "oi"]


class TableTest(unittest.TestCase):
    def test_table_is_valid_against_its_schema(self):
        table = json.loads((SRC / "namespaces.json").read_text(encoding="utf-8"))
        schema = Registry(SRC / "schemas").schema("gart.namespaces.0")
        self.assertEqual(validate(table, schema), [])

    def test_known_namespaces_and_no_gcc(self):
        table = json.loads((SRC / "namespaces.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(table["namespaces"]), NAMESPACES)
        self.assertNotIn("gcc", table["namespaces"])

    def test_schema_rejects_a_missing_language(self):
        schema = Registry(SRC / "schemas").schema("gart.namespaces.0")
        bad = {"kind": "gart.namespaces/0", "namespaces": {"x": {"repo": "r", "description": {"es": "a"}}}}
        self.assertEqual([e.code for e in validate(bad, schema)], ["required"])


class OwnerBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.put("gmod.machine.0", "gmod.machine/0")
        self.put("gworld.pack.0", "gworld.pack/0")

    def put(self, name, ident):
        (self.dir / f"{name}.schema.json").write_text(json.dumps({"$id": ident, "type": "object"}), encoding="utf-8")


class OwnerTest(OwnerBase):
    def test_other_namespace_names_file_and_namespace(self):
        with self.assertRaises(SchemaError) as cm:
            Registry(self.dir, owner="gmod")
        self.assertIn("gworld.pack.0.schema.json", str(cm.exception))
        self.assertIn("'gworld'", str(cm.exception))

    def test_same_folder_without_owner_loads(self):
        self.assertEqual(Registry(self.dir).kinds(), ["gmod.machine/0", "gworld.pack/0"])

    def test_own_folder_loads(self):
        (self.dir / "gworld.pack.0.schema.json").unlink()
        self.assertEqual(Registry(self.dir, owner="gmod").kinds(), ["gmod.machine/0"])

    def test_unknown_owner_is_named(self):
        with self.assertRaises(SchemaError) as cm:
            Registry(self.dir, owner="gcc")
        self.assertIn("unknown namespace 'gcc'", str(cm.exception))

    def test_unreadable_file_is_not_a_new_failure(self):
        (self.dir / "gworld.pack.0.schema.json").unlink()
        (self.dir / "gmod.broken.0.schema.json").write_text("{not json", encoding="utf-8")
        reg = Registry(self.dir, owner="gmod")
        self.assertEqual(reg.unreadable(), ["gmod.broken.0.schema.json"])

    def test_other_namespace_by_file_name_without_id(self):
        (self.dir / "gworld.pack.0.schema.json").write_text(json.dumps({"type": "object"}), encoding="utf-8")
        with self.assertRaises(SchemaError) as cm:
            Registry(self.dir, owner="gmod")
        self.assertIn("gworld.pack.0.schema.json: the file name belongs to namespace 'gworld'", str(cm.exception))
        self.assertIn("'gmod'", str(cm.exception))
        self.assertEqual(Registry(self.dir).names(), ["gmod.machine.0", "gworld.pack.0"])  # without owner: not checked

    def test_unreadable_file_of_other_namespace_is_named_by_its_name(self):
        (self.dir / "gworld.pack.0.schema.json").write_text("{not json", encoding="utf-8")
        with self.assertRaises(SchemaError) as cm:
            Registry(self.dir, owner="gmod")
        self.assertIn("gworld.pack.0.schema.json: the file name belongs to namespace 'gworld'", str(cm.exception))

    def test_file_names_without_a_dot_and_fingerprints_are_not_checked(self):
        (self.dir / "gworld.pack.0.schema.json").unlink()
        (self.dir / "order.schema.json").write_text(json.dumps({"type": "object"}), encoding="utf-8")
        (self.dir / "fingerprints.json").write_text("{}", encoding="utf-8")
        self.assertEqual(Registry(self.dir, owner="gmod").names(), ["gmod.machine.0", "order"])

    def test_package_schemas_are_gart_own(self):
        reg = Registry(SRC / "schemas", owner="gart")
        self.assertIn("gart.common.0", reg.names())
        reg.check()


class CliOwnerTest(OwnerBase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["--schemas", str(self.dir), *args])
        return code, out.getvalue(), err.getvalue()

    def test_owner_with_foreign_schema_is_2_and_names_it(self):
        code, _, err = self.run_cli("list", "--owner", "gmod")
        self.assertEqual(code, 2)
        self.assertIn("gworld.pack.0.schema.json", err)
        self.assertIn("'gworld'", err)

    def test_without_owner_lists(self):
        code, out, _ = self.run_cli("list")
        self.assertEqual((code, out.split()), (0, ["gmod.machine/0", "gworld.pack/0"]))

    def test_unknown_owner_is_2(self):
        code, _, err = self.run_cli("--owner", "nope", "list")
        self.assertEqual(code, 2)
        self.assertIn("unknown namespace 'nope'", err)


class PageTest(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_check_is_green_on_the_repo(self):
        r = self.run_script("--check")
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_check_is_red_with_an_altered_page(self):
        page = ROOT / "docs" / "namespaces.md"
        original = page.read_text(encoding="utf-8")
        self.addCleanup(page.write_text, original, encoding="utf-8")
        page.write_text(original + "extra\n", encoding="utf-8")
        r = self.run_script("--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("out of date with gart/namespaces.json", r.stderr)

    def test_page_lists_every_namespace(self):
        text = (ROOT / "docs" / "namespaces.md").read_text(encoding="utf-8")
        for ns in NAMESPACES:
            self.assertIn(f"| `{ns}` |", text)


if __name__ == "__main__":
    unittest.main()
