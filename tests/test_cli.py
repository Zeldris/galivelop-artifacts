"""gart.cli: `main([...])` of every command, es and en, exit codes and `--json` (gart-H6 step 2)."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from gart.canon import content_hash, file_hash
from gart.cli import main
from gart.i18n import t
from gart.registry import FINGERPRINTS

V1 = "acme.thing/1"
V2 = "acme.thing/2"


def schema(version, field):
    kind = f"acme.thing/{version}"
    return {
        "$id": kind,
        "type": "object",
        "required": ["kind", field],
        "additionalProperties": False,
        "properties": {"kind": {"const": kind}, field: {"type": "string"}},
    }


MIGS_SOURCE = """
from gart.migrate import Migrations

def _up(a):
    return {"kind": "acme.thing/2", "title": a["name"]}

MIGS = Migrations({"acme.thing/1": _up})
NOT_MIGS = 5
"""


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.schemas = self.dir / "schemas"
        self.schemas.mkdir()
        self.put_schema("acme.thing.1", schema(1, "name"))
        self.put_schema("acme.thing.2", schema(2, "title"))

    def put_schema(self, name, content):
        (self.schemas / f"{name}.schema.json").write_text(json.dumps(content), encoding="utf-8")

    def put(self, name, content, raw=False):
        path = self.dir / name
        path.write_text(content if raw else json.dumps(content), encoding="utf-8")
        return str(path)

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["--schemas", str(self.schemas), *args])
        return code, out.getvalue(), err.getvalue()

    def run_raw(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()


class ValidateTest(Base):
    def test_valid(self):
        path = self.put("a.json", {"kind": V1, "name": "x"})
        for lang in ("es", "en"):
            with self.subTest(lang=lang):
                code, out, err = self.run_cli("--lang", lang, "validate", path)
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(out.strip(), t("cli.valid", lang))

    def test_invalid_es_en_exact_text(self):
        path = self.put("a.json", {"kind": V1})
        for lang, text in (("en", '/: missing required property "name"'), ("es", "/: falta la propiedad obligatoria «name»")):
            with self.subTest(lang=lang):
                code, out, err = self.run_cli("--lang", lang, "validate", path)
                self.assertEqual(code, 1)
                self.assertEqual(err.strip(), text)
                self.assertEqual(out, "")

    def test_json(self):
        path = self.put("a.json", {"kind": V1})
        code, out, err = self.run_cli("--lang", "en", "--json", "validate", path)
        self.assertEqual(code, 1)
        self.assertEqual(
            json.loads(out),
            [{"path": "", "code": "required", "params": {"name": "name"},
              "message": '/: missing required property "name"'}],
        )
        path = self.put("ok.json", {"kind": V1, "name": "x"})
        self.assertEqual(self.run_cli("validate", path, "--json")[:2], (0, "[]\n"))

    def test_invalid_json_canon(self):
        path = self.put("a.json", '{"kind": "acme.thing/1", "kind": 2}', raw=True)
        code, out, err = self.run_cli("--lang", "en", "validate", path)
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(err.strip(), t("canon.duplicate_key", "en", key="kind"))
        code, _, err = self.run_cli("--lang", "es", "validate", path)
        self.assertEqual((code, err.strip()), (1, t("canon.duplicate_key", "es", key="kind")))

    def test_no_kind_and_bad_kind(self):
        path = self.put("a.json", {"name": "x"})
        code, _, err = self.run_cli("--lang", "en", "validate", path)
        self.assertEqual((code, err.strip()), (1, t("cli.no_kind", "en")))
        path = self.put("b.json", {"kind": "nope"})
        code, _, err = self.run_cli("--lang", "en", "validate", path)
        self.assertEqual(code, 1)
        self.assertIn("not a valid kind id", err)
        path = self.put("c.json", [1])
        self.assertEqual(self.run_cli("validate", path)[0], 1)

    def test_unknown_kind_is_2(self):
        path = self.put("a.json", {"kind": "acme.other/1"})
        code, out, err = self.run_cli("validate", path)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("unknown schema", err)

    def test_missing_file_is_2(self):
        code, _, err = self.run_cli("--lang", "en", "validate", str(self.dir / "nope.json"))
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err)

    def test_bad_schemas_folder_is_2(self):
        path = self.put("a.json", {"kind": V1})
        code, _, err = self.run_raw("--schemas", str(self.dir / "nope"), "validate", path)
        self.assertEqual(code, 2)
        self.assertIn("cannot read the schemas folder", err)


class MigrateTest(Base):
    def setUp(self):
        super().setUp()
        self.mod = f"gart_cli_migs_{id(self)}"
        (self.dir / f"{self.mod}.py").write_text(MIGS_SOURCE, encoding="utf-8")
        sys.path.insert(0, str(self.dir))
        self.addCleanup(self.cleanup)
        self.path = self.put("a.json", {"kind": V1, "name": "x"})

    def cleanup(self):
        sys.path.remove(str(self.dir))
        sys.modules.pop(self.mod, None)

    def test_migrate(self):
        code, out, err = self.run_cli("migrate", self.path, "--to", V2, "--migrations", f"{self.mod}:MIGS")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, json.dumps({"kind": V2, "title": "x"}, indent=2) + "\n")

    def test_without_migrations(self):
        for lang in ("en", "es"):
            with self.subTest(lang=lang):
                code, out, err = self.run_cli("--lang", lang, "migrate", self.path, "--to", V2)
                self.assertEqual((code, out), (1, ""))
                self.assertEqual(err.strip(), t("migrate.missing", lang, step=V1))

    def test_output_invalid_lists_errors(self):
        (self.dir / f"{self.mod}.py").write_text(
            MIGS_SOURCE.replace('"title": a["name"]', '"title": 3'), encoding="utf-8")
        code, _, err = self.run_cli("--lang", "en", "migrate", self.path, "--to", V2, "--migrations", f"{self.mod}:MIGS")
        self.assertEqual(code, 1)
        lines = err.strip().splitlines()
        self.assertIn(t("migrate.output_invalid", "en", step=V1, to=V2), lines[0])
        self.assertIn("/title: must be of type string", lines[1])

    def test_bad_migrations_is_2(self):
        cases = {
            "nocolon": "usage",
            ":MIGS": "usage",
            f"{self.mod}:": "usage",
            "no_such_module_xyz:MIGS": "cannot import",
            f"{self.mod}:MISSING": "no attribute",
            f"{self.mod}:NOT_MIGS": "not a Migrations",
        }
        for spec, word in cases.items():
            with self.subTest(spec=spec):
                code, out, err = self.run_cli("--lang", "en", "migrate", self.path, "--to", V2, "--migrations", spec)
                self.assertEqual((code, out), (2, ""))
                self.assertIn(word, err)

    def test_migrations_module_sys_exit_is_2(self):
        (self.dir / f"{self.mod}.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        code, out, err = self.run_cli("--lang", "en", "migrate", self.path, "--to", V2, "--migrations", f"{self.mod}:MIGS")
        self.assertEqual((code, out), (2, ""))
        self.assertIn(t("cli.migrations_import", "en", spec=f"{self.mod}:MIGS", error="SystemExit(0)"), err)

    def test_bad_target_is_1(self):
        code, _, err = self.run_cli("--lang", "en", "migrate", self.path, "--to", "acme.thing/0")
        self.assertEqual(code, 1)
        self.assertEqual(err.strip(), t("migrate.backward", "en", kind=V1, to="acme.thing/0"))


class SimpleCommandsTest(Base):
    def test_list(self):
        code, out, err = self.run_cli("list")
        self.assertEqual((code, out, err), (0, f"{V1}\n{V2}\n", ""))
        code, out, _ = self.run_cli("list", "--json")
        self.assertEqual((code, json.loads(out)), (0, [V1, V2]))

    def test_show(self):
        code, out, _ = self.run_cli("show", V1)
        self.assertEqual((code, json.loads(out)), (0, schema(1, "name")))
        code, _, err = self.run_cli("show", "acme.other/1")
        self.assertEqual(code, 2)
        self.assertIn("unknown schema", err)

    def test_hash(self):
        art = {"kind": V1, "name": "x", "meta": {"a": 1}}
        path = self.put("a.json", art)
        self.assertEqual(self.run_cli("hash", path), (0, content_hash(art) + "\n", ""))
        self.assertEqual(self.run_cli("hash", "--bytes", path), (0, file_hash(path) + "\n", ""))
        self.assertNotEqual(content_hash(art), file_hash(path))

    def test_hash_bytes_does_not_parse(self):
        path = self.put("a.json", "{not json", raw=True)
        self.assertEqual(self.run_cli("hash", path, "--bytes")[0], 0)
        code, _, err = self.run_cli("--lang", "en", "hash", path)
        self.assertEqual(code, 1)
        self.assertIn("invalid JSON", err)

    def test_hash_bytes_of_a_binary(self):
        import hashlib
        path = self.dir / "bin.dat"
        path.write_bytes(b"\xff\xfe\x00")
        want = "sha256:" + hashlib.sha256(b"\xff\xfe\x00").hexdigest()
        self.assertEqual(self.run_cli("hash", "--bytes", str(path)), (0, want + "\n", ""))

    def test_hash_bytes_missing_file_is_2(self):
        code, out, err = self.run_cli("--lang", "en", "hash", "--bytes", str(self.dir / "nope"))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("cannot read", err)

    def test_ref(self):
        art = {"kind": V1, "name": "x"}
        path = self.put("a.json", art)
        code, out, _ = self.run_cli("ref", path)
        self.assertEqual((code, json.loads(out)), (0, {"kind": V1, "hash": content_hash(art)}))
        code, _, err = self.run_cli("--lang", "en", "ref", self.put("b.json", {"x": 1}))
        self.assertEqual((code, err.strip()), (1, t("cli.no_kind", "en")))


class FingerprintsTest(Base):
    def test_print(self):
        code, out, _ = self.run_cli("fingerprints")
        data = json.loads(out)
        self.assertEqual((code, sorted(data)), (0, [V1, V2]))
        self.assertTrue(data[V1].startswith("sha256:"))

    def test_write_then_check_and_byte_change(self):
        code, out, err = self.run_cli("--lang", "en", "fingerprints", "--write")
        self.assertEqual((code, err), (0, ""))
        written = (self.schemas / FINGERPRINTS).read_text(encoding="utf-8")
        self.assertTrue(written.endswith("}\n"))
        self.assertEqual(json.loads(written), json.loads(self.run_cli("fingerprints")[1]))
        self.assertEqual(self.run_cli("--lang", "en", "fingerprints", "--check")[:2], (0, t("cli.fingerprints.ok", "en") + "\n"))
        changed = schema(1, "name")
        changed["properties"]["name"]["maxLength"] = 5
        self.put_schema("acme.thing.1", changed)
        code, out, err = self.run_cli("fingerprints", "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("fingerprint mismatch", err)

    def test_write_without_permission_is_2(self):
        with mock.patch.object(Path, "write_text", side_effect=PermissionError("denied")):
            code, out, err = self.run_cli("--lang", "en", "fingerprints", "--write")
        target = str(self.schemas / FINGERPRINTS)
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err.strip(), t("cli.write_failed", "en", path=target, error=PermissionError("denied")))
        self.assertIn("cannot write", err)
        self.assertNotIn("{", err)

    def test_check_without_file_fails(self):
        code, _, err = self.run_cli("fingerprints", "--check")
        self.assertEqual(code, 1)
        self.assertIn("no fingerprint", err)

    def test_write_with_invalid_schema_writes_nothing(self):
        bad = schema(1, "name")
        bad["bogus"] = 1
        self.put_schema("acme.bad.1", {**bad, "$id": "acme.bad/1"})
        code, out, err = self.run_cli("fingerprints", "--write")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("acme.bad.1.schema.json", err)
        self.assertFalse((self.schemas / FINGERPRINTS).exists())

    def test_check_with_invalid_schema_or_duplicate_kind_is_2(self):
        self.run_cli("fingerprints", "--write")
        bad = schema(1, "name")
        bad["bogus"] = 1
        self.put_schema("acme.bad.1", {**bad, "$id": "acme.bad/1"})
        code, out, err = self.run_cli("fingerprints", "--check")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("acme.bad.1.schema.json", err)
        (self.schemas / "acme.bad.1.schema.json").unlink()
        self.put_schema("acme.dup.1", schema(1, "name"))
        code, out, err = self.run_cli("fingerprints", "--check")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("duplicate kind id", err)

    def test_empty_schemas_is_2(self):
        for cmd in (["list"], ["fingerprints", "--write"]):
            with self.subTest(cmd=cmd):
                code, out, err = self.run_raw("--lang", "en", "--schemas", "", *cmd)
                self.assertEqual((code, out), (2, ""))
                self.assertEqual(err.strip(), t("cli.schemas_empty", "en"))

    def test_write_and_check_together_is_usage(self):
        self.assertEqual(self.run_cli("fingerprints", "--write", "--check")[0], 2)


class OptionsTest(Base):
    def test_options_before_and_after(self):
        path = self.put("a.json", {"kind": V1})
        a = self.run_raw("--lang", "es", "--schemas", str(self.schemas), "validate", path)
        b = self.run_raw("validate", path, "--lang", "es", "--schemas", str(self.schemas))
        c = self.run_raw("validate", "--lang=es", path, "--schemas", str(self.schemas))
        self.assertEqual(a, b)
        self.assertEqual(a, c)
        self.assertIn("falta la propiedad", a[2])
        self.assertEqual(a[0], 1)

    def test_after_does_not_overwrite_global(self):
        path = self.put("a.json", {"kind": V1})
        code, _, err = self.run_raw("--lang", "es", "--schemas", str(self.schemas), "validate", path)
        self.assertIn("falta", err)

    def test_default_schemas_is_the_package_folder(self):
        code, out, _ = self.run_raw("list")
        self.assertEqual(code, 0)
        self.assertIn("gart.common/0", out.split())

    def test_default_lang_from_env(self):
        from unittest import mock
        path = self.put("a.json", {"kind": V1})
        with mock.patch.dict("os.environ", {"GART_LANG": "es"}):
            self.assertIn("falta", self.run_cli("validate", path)[2])
        with mock.patch.dict("os.environ", {"GART_LANG": "en"}):
            self.assertIn("missing required", self.run_cli("validate", path)[2])

    def test_help_in_both_languages(self):
        # argparse exits on --help; `main` catches the SystemExit and returns its code (0), so it always returns an int.
        es = self.run_raw("--lang", "es", "--help")
        en = self.run_raw("--lang=en", "--help")
        self.assertEqual((es[0], en[0]), (0, 0))
        flat = lambda text: " ".join(text.split())  # argparse wraps lines
        self.assertIn(t("cli.description", "es"), flat(es[1]))
        self.assertIn(t("cli.description", "en"), flat(en[1]))
        self.assertNotEqual(es[1], en[1])
        sub_es = self.run_raw("--lang", "es", "validate", "--help")
        sub_en = self.run_raw("--lang", "en", "validate", "--help")
        self.assertIn(t("cli.help.validate", "es"), sub_es[1])
        self.assertIn(t("cli.help.validate", "en"), sub_en[1])

    def test_usage_errors_are_2(self):
        for args in (["bogus"], [], ["validate"], ["--lang", "fr", "list"], ["migrate", "x.json"]):
            with self.subTest(args=args):
                code, out, err = self.run_raw(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err)


if __name__ == "__main__":
    unittest.main()
