"""`gart vendor`, `gart vendor --check` and `vendor_check` (gart-H11 step 2, invariant 11): each code is checked by its reason."""

import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import gart
from gart import __version__, vendor_check
from gart.cli import main
from gart.i18n import format_error, t
from gart.registry import Registry
from gart.schema import ValidationError, validate
from gart.vendor import VendorError, vendor_foreign, vendor_package

SRC = Path(gart.__file__).parent
SCHEMAS = SRC / "schemas"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class VendorBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dest = Path(self._tmp.name)
        self.copy = self.dest / "gart"

    def package(self):
        return vendor_package(self.dest)

    def codes(self, path=None):
        return [(e.code, e.path) for e in vendor_check(path or self.copy)]


class PackageCopyTest(VendorBase):
    def test_manifest_is_valid_and_sorted_without_itself(self):
        manifest = self.package()
        on_disk = json.loads((self.copy / "VENDOR.json").read_text(encoding="utf-8"))
        self.assertEqual(on_disk, manifest)
        schema = Registry(SCHEMAS).schema("gart.vendor.0")
        self.assertEqual(validate(on_disk, schema), [])
        self.assertEqual((manifest["kind"], manifest["source"], manifest["role"]),
                         ("gart.vendor/0", "galivelop-artifacts", "package"))
        self.assertEqual(manifest["version"], __version__)
        self.assertEqual(list(manifest["files"]), sorted(manifest["files"]))
        self.assertNotIn("VENDOR.json", manifest["files"])
        self.assertIn(".gitattributes", manifest["files"])
        self.assertIn("schemas/gart.vendor.0.schema.json", manifest["files"])
        self.assertIn("locales/es.json", manifest["files"])

    def test_text_format_and_gitattributes(self):
        self.package()
        text = (self.copy / "VENDOR.json").read_text(encoding="utf-8")
        data = json.loads(text)
        self.assertEqual(text, json.dumps(data, indent=2, sort_keys=True) + "\n")
        self.assertEqual((self.copy / ".gitattributes").read_bytes(), b"* -text\n")

    def test_hashes_are_sha256_of_the_bytes_and_no_pycache(self):
        manifest = self.package()
        for rel, digest in manifest["files"].items():
            self.assertEqual(digest, "sha256:" + hashlib.sha256((self.copy / rel).read_bytes()).hexdigest(), rel)
        found = [p for p in self.copy.rglob("*") if p.name == "__pycache__" or p.suffix == ".pyc"]
        self.assertEqual(found, [])

    def test_clean_copy_has_no_errors(self):
        self.package()
        self.assertEqual(vendor_check(self.copy), [])

    def test_a_copy_of_a_copy_has_no_stale_manifest(self):
        self.package()
        self.assertEqual(vendor_check(self.copy), [])
        self.assertEqual(sorted(vendor_package(self.dest, update=True)["files"]), sorted(
            json.loads((self.copy / "VENDOR.json").read_text(encoding="utf-8"))["files"]))


class ExistingDestinationTest(VendorBase):
    def test_existing_without_update_fails_and_touches_nothing(self):
        self.copy.mkdir()
        (self.copy / "mine.txt").write_text("keep", encoding="utf-8")
        with self.assertRaises(VendorError) as cm:
            vendor_package(self.dest)
        self.assertEqual(cm.exception.code, "vendor.exists")
        self.assertEqual([p.name for p in self.copy.iterdir()], ["mine.txt"])
        self.assertEqual([p.name for p in self.dest.iterdir()], ["gart"])  # no temp folder left behind

    def test_update_replaces_whole(self):
        self.package()
        (self.copy / "old.py").write_text("x", encoding="utf-8")
        (self.copy / "cli.py").write_text("edited", encoding="utf-8")
        vendor_package(self.dest, update=True)
        self.assertFalse((self.copy / "old.py").exists())
        self.assertEqual(vendor_check(self.copy), [])
        self.assertEqual([p.name for p in self.dest.iterdir()], ["gart"])


    def test_update_keeps_the_old_copy_if_the_replacement_fails(self):
        self.package()
        (self.copy / "mine.txt").write_text("keep", encoding="utf-8")
        real = os.replace

        def flaky(src, dst):
            if Path(dst) == self.copy and Path(src).name == "copy":  # the move of the new copy into place
                raise OSError("boom")
            return real(src, dst)

        with mock.patch("gart.vendor.os.replace", flaky):
            with self.assertRaises(VendorError) as cm:
                vendor_package(self.dest, update=True)
        self.assertEqual(cm.exception.code, "vendor.io")
        self.assertEqual((self.copy / "mine.txt").read_text(encoding="utf-8"), "keep")
        self.assertEqual([p.name for p in self.dest.iterdir()], ["gart"])

    def test_foreign_source_gart_is_refused_in_any_case(self):
        src = self.dest / "src"
        src.mkdir()
        (src / "a.schema.json").write_text("{}", encoding="utf-8")
        for name in ("gart", "GART", "Gart"):
            with self.assertRaises(VendorError) as cm:
                vendor_foreign(self.dest / "out", src, name, "1")
            self.assertEqual(cm.exception.code, "vendor.source", name)
        self.assertFalse((self.dest / "out").exists())


class CheckTest(VendorBase):
    def setUp(self):
        super().setUp()
        self.package()

    def test_edit_is_modified_and_names_the_file(self):
        (self.copy / "canon.py").write_text("# edited\n", encoding="utf-8")
        errors = vendor_check(self.copy)
        self.assertEqual([(e.code, e.path, e.params) for e in errors],
                         [("vendor.modified", "canon.py", {"file": "canon.py"})])
        self.assertEqual(format_error(errors[0], "en"), "canon.py: file modified since VENDOR.json")
        self.assertIsInstance(errors[0], ValidationError)

    def test_crlf_counts_as_modified(self):
        path = self.copy / "locales" / "en.json"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.codes(), [("vendor.modified", "locales/en.json")])

    def codes_in_subprocess(self):
        """`codes()` run in a subprocess with a timeout: a check that opens a FIFO would block for ever."""
        code = ("import json, sys; from gart.vendor import vendor_check; "
                "print(json.dumps([[e.code, e.path] for e in vendor_check(sys.argv[1])]))")
        done = subprocess.run([sys.executable, "-c", code, str(self.copy)], cwd=str(SRC.parent),
                              capture_output=True, text=True, timeout=20)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [tuple(e) for e in json.loads(done.stdout)]

    @unittest.skipUnless(hasattr(os, "mkfifo"), "no FIFOs on this system")
    def test_fifo_is_modified_and_not_opened(self):
        (self.copy / "ref.py").unlink()
        os.mkfifo(self.copy / "ref.py")
        self.assertEqual(self.codes_in_subprocess(), [("vendor.modified", "ref.py")])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "no FIFOs on this system")
    def test_symlink_to_a_fifo_is_modified_and_not_opened(self):
        fifo = self.dest / "pipe"
        os.mkfifo(fifo)
        (self.copy / "ref.py").unlink()
        (self.copy / "ref.py").symlink_to(fifo)
        self.assertEqual(self.codes_in_subprocess(), [("vendor.modified", "ref.py")])

    def test_symlink_with_the_same_bytes_is_modified(self):
        same = self.dest / "ref.py"
        shutil.copyfile(self.copy / "ref.py", same)
        (self.copy / "ref.py").unlink()
        (self.copy / "ref.py").symlink_to(same)
        self.assertEqual(self.codes(), [("vendor.modified", "ref.py")])

    def test_delete_is_missing(self):
        (self.copy / "ref.py").unlink()
        self.assertEqual(self.codes(), [("vendor.missing", "ref.py")])

    def test_add_is_extra(self):
        (self.copy / "schemas" / "new.txt").write_text("x", encoding="utf-8")
        self.assertEqual(self.codes(), [("vendor.extra", "schemas/new.txt")])

    def test_pycache_is_ignored_and_order_is_stable(self):
        (self.copy / "__pycache__").mkdir()
        (self.copy / "__pycache__" / "x.cpython-313.pyc").write_bytes(b"x")
        (self.copy / "zz.pyc").write_bytes(b"x")
        self.assertEqual(vendor_check(self.copy), [])
        (self.copy / "z.py").write_text("x", encoding="utf-8")
        (self.copy / "ref.py").unlink()
        (self.copy / "a.py").write_text("x", encoding="utf-8")
        (self.copy / "canon.py").write_text("x", encoding="utf-8")
        self.assertEqual(self.codes(), [("vendor.extra", "a.py"), ("vendor.modified", "canon.py"),
                                        ("vendor.missing", "ref.py"), ("vendor.extra", "z.py")])

    def manifest_error(self, write):
        write(self.copy / "VENDOR.json")
        errors = vendor_check(self.copy)
        self.assertEqual([(e.code, e.path) for e in errors], [("vendor.manifest", "VENDOR.json")])
        return errors[0].params["reason"]

    def test_broken_manifest(self):
        self.assertIn("not valid JSON", self.manifest_error(lambda p: p.write_text("{nope", encoding="utf-8")))
        self.assertIn("cannot read", self.manifest_error(lambda p: p.write_bytes(b"\xff\xfe")))
        self.assertIn("cannot read", self.manifest_error(lambda p: (p.unlink(), p.mkdir())))

    def test_manifest_with_a_wrong_field(self):
        good = json.loads(json.dumps(vendor_package(self.dest, update=True)))

        def write(data):
            return lambda p: p.write_text(json.dumps(data), encoding="utf-8")

        self.assertIn("/role (enum)", self.manifest_error(write({**good, "role": "other"})))
        self.assertIn("/files/x (pattern)", self.manifest_error(write({**good, "files": {"x": "sha256:abc"}})))
        self.assertIn("(additionalProperties)", self.manifest_error(write({**good, "extra": 1})))
        for path in ("/abs.py", "../up.py", "a/../b.py", "a\\b.py"):
            self.assertIn("(propertyNames)", self.manifest_error(write({**good, "files": {path: good["files"]["canon.py"]}})), path)
        self.assertIn("(type)", self.manifest_error(write([])))

    def test_not_a_copy_folder(self):
        errors = vendor_check(self.dest / "nothing")
        self.assertEqual([e.code for e in errors], ["vendor.manifest"])


class ForeignTest(VendorBase):
    def test_foreign_copy_goes_to_source_folder(self):
        manifest = vendor_foreign(self.dest, SCHEMAS, "other-repo", "v9")
        folder = self.dest / "other-repo"
        self.assertEqual((manifest["role"], manifest["source"], manifest["version"]), ("foreign", "other-repo", "v9"))
        self.assertEqual(sorted(manifest["files"]),
                         sorted([".gitattributes"] + [p.name for p in SCHEMAS.glob("*.schema.json")]))
        self.assertEqual(sorted(p.name for p in folder.iterdir()), sorted(list(manifest["files"]) + ["VENDOR.json"]))
        self.assertEqual(validate(manifest, Registry(SCHEMAS).schema("gart.vendor.0")), [])
        self.assertEqual(vendor_check(folder), [])
        (folder / "gart.diff.0.schema.json").unlink()
        self.assertEqual([(e.code, e.path) for e in vendor_check(folder)], [("vendor.missing", "gart.diff.0.schema.json")])

    def test_foreign_skips_subfolders_and_other_files(self):
        src = self.dest / "src"
        (src / "sub").mkdir(parents=True)
        (src / "a.schema.json").write_text("{}", encoding="utf-8")
        (src / "notes.md").write_text("x", encoding="utf-8")
        (src / "fingerprints.json").write_text("{}", encoding="utf-8")
        (src / "sub" / "b.schema.json").write_text("{}", encoding="utf-8")
        manifest = vendor_foreign(self.dest / "out", src, "r", "1")
        self.assertEqual(sorted(manifest["files"]), [".gitattributes", "a.schema.json", "fingerprints.json"])

    def test_foreign_refuses_existing_and_bad_input(self):
        vendor_foreign(self.dest, SCHEMAS, "r", "1")
        with self.assertRaises(VendorError) as cm:
            vendor_foreign(self.dest, SCHEMAS, "r", "1")
        self.assertEqual(cm.exception.code, "vendor.exists")
        vendor_foreign(self.dest, SCHEMAS, "r", "2", update=True)
        for bad in ("", "..", "a/b", "a\\b", "."):
            with self.assertRaises(VendorError) as cm:
                vendor_foreign(self.dest, SCHEMAS, bad, "1")
            self.assertEqual(cm.exception.code, "vendor.source", bad)
        with self.assertRaises(VendorError) as cm:
            vendor_foreign(self.dest, self.dest / "empty-nothing", "r2", "1")
        self.assertEqual(cm.exception.code, "vendor.io")
        (self.dest / "e").mkdir()
        with self.assertRaises(VendorError) as cm:
            vendor_foreign(self.dest, self.dest / "e", "r3", "1")
        self.assertEqual(cm.exception.code, "vendor.no_schemas")


class CliTest(VendorBase):
    def test_end_to_end(self):
        code, out, err = run("vendor", str(self.dest), "--lang", "en")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("copied", out)
        self.assertEqual(run("vendor", "--check", str(self.copy), "--lang", "en"), (0, "the copy matches VENDOR.json\n", ""))
        (self.copy / "kind_id.py").write_text("# edited\n", encoding="utf-8")
        (self.copy / "extra.py").write_text("x", encoding="utf-8")
        (self.copy / "ref.py").unlink()
        code, out, err = run("vendor", "--check", str(self.copy), "--lang", "en")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err.splitlines(), [
            "extra.py: file that is not in VENDOR.json",
            "kind_id.py: file modified since VENDOR.json",
            "ref.py: a file listed in VENDOR.json is missing",
        ])

    def test_check_in_spanish_and_json(self):
        run("vendor", str(self.dest))
        (self.copy / "canon.py").write_text("# edited\n", encoding="utf-8")
        code, out, err = run("vendor", "--check", str(self.copy), "--lang", "es")
        self.assertEqual((code, out, err), (1, "", "canon.py: archivo modificado respecto a VENDOR.json\n"))
        code, out, err = run("vendor", "--check", str(self.copy), "--json", "--lang", "en")
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(json.loads(out), [{
            "path": "canon.py", "code": "vendor.modified", "params": {"file": "canon.py"},
            "message": "canon.py: file modified since VENDOR.json"}])
        (self.copy / "canon.py").write_bytes((SRC / "canon.py").read_bytes())
        self.assertEqual(run("vendor", "--check", str(self.copy), "--json"), (0, "[]\n", ""))

    def test_broken_manifest_from_the_cli(self):
        run("vendor", str(self.dest))
        (self.copy / "VENDOR.json").write_text("[", encoding="utf-8")
        code, out, err = run("vendor", "--check", str(self.copy), "--lang", "en")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("VENDOR.json: VENDOR.json is not valid (not valid JSON", err)

    def test_existing_destination_is_a_usage_error(self):
        self.assertEqual(run("vendor", str(self.dest))[0], 0)
        (self.copy / "mine.txt").write_text("keep", encoding="utf-8")
        for lang, text in (("en", "already exists; use --update to replace it"), ("es", "ya existe; usa --update para reemplazarlo")):
            code, out, err = run("vendor", str(self.dest), "--lang", lang)
            self.assertEqual((code, out), (2, ""))
            self.assertIn(text, err)
            self.assertTrue((self.copy / "mine.txt").exists())
        self.assertEqual(run("vendor", str(self.dest), "--update")[0], 0)
        self.assertFalse((self.copy / "mine.txt").exists())

    def test_foreign_and_json(self):
        code, out, err = run("vendor", str(self.dest), "--foreign", str(SCHEMAS), "--source", "gart-schemas",
                             "--version", "7", "--json")
        self.assertEqual((code, err), (0, ""))
        manifest = json.loads(out)
        self.assertEqual((manifest["role"], manifest["source"], manifest["version"]), ("foreign", "gart-schemas", "7"))
        self.assertEqual(run("vendor", "--check", str(self.dest / "gart-schemas"))[0], 0)

    def test_usage_errors(self):
        d = str(self.dest)
        cases = [
            (("vendor",), "the destination folder is missing"),
            (("vendor", d, "--foreign", str(SCHEMAS)), "--foreign needs --source and --version"),
            (("vendor", d, "--source", "x"), "--foreign needs --source and --version"),
            (("vendor", "--check", d, d), "--check is used alone"),
            (("vendor", "--check", d, "--update"), "--check is used alone"),
            (("vendor", d, "--foreign", str(SCHEMAS), "--source", "a/b", "--version", "1"), "plain folder name"),
            (("vendor", d, "--foreign", str(self.dest / "no"), "--source", "x", "--version", "1"), "cannot write"),
        ]
        for argv, text in cases:
            code, out, err = run(*argv, "--lang", "en")
            self.assertEqual((code, out), (2, ""), argv)
            self.assertIn(text, err, argv)


class CatalogTest(unittest.TestCase):
    def test_every_new_code_has_both_languages(self):
        for code in ("manifest", "modified", "missing", "extra"):
            for lang in ("es", "en"):
                self.assertNotEqual(t(f"schema.vendor.{code}", lang), f"schema.vendor.{code}", (code, lang))
        for key in ("exists", "not_dir", "not_file", "io", "source", "version", "no_schemas"):
            for lang in ("es", "en"):
                self.assertNotEqual(t(f"vendor.{key}", lang), f"vendor.{key}", (key, lang))


if __name__ == "__main__":
    unittest.main()
