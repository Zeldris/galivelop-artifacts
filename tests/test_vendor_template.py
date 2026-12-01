"""The consumer's test (template `gart/templates/test_vendor.py.tmpl`) and `gart vendor --test` (gart-H11 step 3, invariant 11).

The written test runs in a subprocess on a temporary copy; each failure is checked by the file it names."""

import ast
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import gart
from gart.cli import main
from gart.i18n import t
from gart.vendor import TEMPLATE, VendorError, vendor_package, write_vendor_test

SRC = Path(gart.__file__).parent


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TemplateBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        vendor_package(self.root)
        self.copy = self.root / "gart"
        self.test = self.root / "test_vendor.py"
        write_vendor_test(self.test, ["gart"])

    def unittest_run(self):
        """(exit code, output) of the written test, run from an empty folder so nothing of gart is on its path."""
        with tempfile.TemporaryDirectory() as cwd:
            done = subprocess.run([sys.executable, "-I", str(self.test)], cwd=cwd,
                                  capture_output=True, text=True, timeout=20)
        return done.returncode, done.stderr + done.stdout


class RunTest(TemplateBase):
    def test_clean_copy_passes(self):
        code, out = self.unittest_run()
        self.assertEqual(code, 0, out)

    def test_pycache_is_ignored(self):
        (self.copy / "__pycache__").mkdir()
        (self.copy / "__pycache__" / "x.pyc").write_bytes(b"x")
        (self.copy / "y.pyc").write_bytes(b"y")
        self.assertEqual(self.unittest_run()[0], 0)

    def test_edit_names_the_file(self):
        (self.copy / "canon.py").write_text("# edited\n", encoding="utf-8")
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("gart/canon.py: modified since VENDOR.json", out)
        self.assertNotIn("kind_id.py", out)

    def test_delete_names_the_file(self):
        (self.copy / "schemas" / "gart.vendor.0.schema.json").unlink()
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("gart/schemas/gart.vendor.0.schema.json: missing", out)

    def test_add_names_the_file(self):
        (self.copy / "extra.py").write_text("x", encoding="utf-8")
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("gart/extra.py: extra", out)

    def test_broken_manifest_names_it(self):
        (self.copy / "VENDOR.json").write_text("{", encoding="utf-8")
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("VENDOR.json: cannot be read", out)

    def test_two_copies_and_one_fails(self):
        foreign = self.root / "other"
        (foreign).mkdir()
        (foreign / "a.schema.json").write_text("{}", encoding="utf-8")
        from gart.vendor import vendor_foreign
        vendor_foreign(self.root, foreign, "other-repo", "1")
        write_vendor_test(self.test, ["gart", "other-repo"], update=True)
        self.assertEqual(self.unittest_run()[0], 0)
        (self.root / "other-repo" / "a.schema.json").write_text("{ }", encoding="utf-8")
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("other-repo/a.schema.json: modified", out)
        self.assertNotIn("gart/canon.py", out)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "no FIFOs on this system")
    def test_fifo_and_symlink_to_a_fifo_are_modified_and_do_not_block(self):
        fifo = self.root / "pipe"
        os.mkfifo(fifo)
        (self.copy / "ref.py").unlink()
        os.mkfifo(self.copy / "ref.py")
        (self.copy / "canon.py").unlink()
        (self.copy / "canon.py").symlink_to(fifo)
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("gart/ref.py: modified since VENDOR.json", out)
        self.assertIn("gart/canon.py: modified since VENDOR.json", out)

    def test_symlink_with_the_same_bytes_is_modified(self):
        same = self.root / "ref.py"
        shutil.copyfile(self.copy / "ref.py", same)
        (self.copy / "ref.py").unlink()
        (self.copy / "ref.py").symlink_to(same)
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("gart/ref.py: modified since VENDOR.json", out)

    def test_copy_one_level_up(self):
        test = self.root / "tests" / "test_vendor.py"
        code, out, err = run("vendor", "--test", str(test), "--copy", "../gart")
        self.assertEqual((code, err), (0, ""))
        self.assertIn('COPIES = ["../gart"]', test.read_text(encoding="utf-8"))
        self.test = test
        code, out = self.unittest_run()
        self.assertEqual(code, 0, out)
        self.assertIn("Ran 2 tests", out)
        (self.copy / "canon.py").write_text("# edited\n", encoding="utf-8")
        code, out = self.unittest_run()
        self.assertEqual(code, 1, out)
        self.assertIn("../gart/canon.py: modified since VENDOR.json", out)

    def test_the_copy_of_the_package_has_the_template(self):
        self.assertTrue((self.copy / "templates" / "test_vendor.py.tmpl").exists())
        self.assertTrue(vendor_manifest_has(self.copy, "templates/test_vendor.py.tmpl"))


def vendor_manifest_has(copy, rel):
    return rel in json.loads((copy / "VENDOR.json").read_text(encoding="utf-8"))["files"]


class SourceTest(unittest.TestCase):
    def test_template_imports_only_the_standard_modules(self):
        tree = ast.parse(TEMPLATE.read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                names.add(node.module)
        self.assertEqual(names, {"hashlib", "json", "os", "stat", "unittest"})

    def test_no_test_file_inside_the_package(self):
        # pytest would collect it inside a consumer's copy (`gart/templates/`) and clash with its own tests.
        found = [os.path.join(base, n) for base, _, names in os.walk(SRC) for n in names
                 if n.startswith("test_") and n.endswith(".py")]
        self.assertEqual(found, [])
        self.assertEqual(TEMPLATE.name, "test_vendor.py.tmpl")

    def test_written_file_only_changes_the_copies_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "t" / "test_vendor.py"
            write_vendor_test(target, ["vendor/gart", "x"])
            text = target.read_text(encoding="utf-8")
            self.assertIn('COPIES = ["vendor/gart", "x"]\n', text)
            self.assertEqual(text.replace('COPIES = ["vendor/gart", "x"]\n', 'COPIES = ["gart"]\n'),
                             TEMPLATE.read_text(encoding="utf-8"))

    def test_bad_copies_and_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "test_vendor.py"
            for bad in ("", "/abs", "/x", "a//b", "a\\b", ".", "..", "../..", "a/../b", "../a/../b", "./a", "../", "..//a"):
                with self.assertRaises(VendorError) as ctx:
                    write_vendor_test(target, [bad])
                self.assertEqual(ctx.exception.code, "vendor.copy", bad)
            self.assertFalse(target.exists())
            write_vendor_test(target, ["../gart", "../../x/gart"])
            self.assertIn('COPIES = ["../gart", "../../x/gart"]', target.read_text(encoding="utf-8"))
            target.write_text("mine", encoding="utf-8")
            with self.assertRaises(VendorError) as ctx:
                write_vendor_test(target)
            self.assertEqual(ctx.exception.code, "vendor.exists")
            self.assertEqual(target.read_text(encoding="utf-8"), "mine")
            with self.assertRaises(VendorError) as ctx:
                write_vendor_test(tmp, update=True)
            self.assertEqual(ctx.exception.code, "vendor.not_file")

    def test_empty_copies_is_vendor_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "test_vendor.py"
            with self.assertRaises(VendorError) as ctx:
                write_vendor_test(target, [])
            self.assertEqual(ctx.exception.code, "vendor.copy")
            self.assertFalse(target.exists())

    def test_symlink_target_is_refused_and_not_written_through(self):
        with tempfile.TemporaryDirectory() as tmp:
            outside = Path(tmp) / "outside.txt"
            outside.write_text("keep", encoding="utf-8")
            link = Path(tmp) / "test_vendor.py"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks not available")
            with self.assertRaises(VendorError) as ctx:
                write_vendor_test(link, update=True)
            self.assertEqual(ctx.exception.code, "vendor.not_file")
            self.assertEqual(outside.read_text(encoding="utf-8"), "keep")


class CliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.test = self.root / "tests" / "test_vendor.py"

    def test_end_to_end_in_both_languages(self):
        for lang, word in (("en", "test written to"), ("es", "test escrito en")):
            self.test.unlink(missing_ok=True)
            code, out, err = run("vendor", "--test", str(self.test), "--copy", "vendor/gart", "--copy", "vendor/x", "--lang", lang)
            self.assertEqual((code, err), (0, ""))
            self.assertIn(word, out)
            self.assertIn('COPIES = ["vendor/gart", "vendor/x"]', self.test.read_text(encoding="utf-8"))

    def test_default_copy_and_json(self):
        code, out, err = run("vendor", "--test", str(self.test), "--json")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(json.loads(out), {"path": str(self.test), "copies": ["gart"]})
        self.assertIn('COPIES = ["gart"]', self.test.read_text(encoding="utf-8"))

    def test_existing_file_needs_update(self):
        self.assertEqual(run("vendor", "--test", str(self.test))[0], 0)
        self.test.write_text("mine", encoding="utf-8")
        for lang, text in (("en", "already exists; use --update to replace it"), ("es", "ya existe; usa --update para reemplazarlo")):
            code, out, err = run("vendor", "--test", str(self.test), "--lang", lang)
            self.assertEqual((code, out), (2, ""))
            self.assertIn(text, err)
            self.assertEqual(self.test.read_text(encoding="utf-8"), "mine")
        self.assertEqual(run("vendor", "--test", str(self.test), "--update")[0], 0)
        self.assertIn("class VendorCopiesTest", self.test.read_text(encoding="utf-8"))

    def test_usage_errors(self):
        d, f = str(self.root), str(self.test)
        cases = [
            (("vendor", "--test", f, "--check", d), "--test takes a file"),
            (("vendor", "--test", f, d), "--test takes a file"),
            (("vendor", "--test", f, "--foreign", d, "--source", "x", "--version", "1"), "--test takes a file"),
            (("vendor", d, "--copy", "gart"), "--copy is only for --test"),
            (("vendor", "--test", f, "--copy", "a/../b"), "--copy must be a relative folder"),
            (("vendor", "--test", f, "--copy", "/x"), "--copy must be a relative folder"),
        ]
        for argv, text in cases:
            code, out, err = run(*argv, "--lang", "en")
            self.assertEqual((code, out), (2, ""), argv)
            self.assertIn(text, err, argv)
        self.assertFalse(self.test.exists())

    def test_texts_in_both_languages(self):
        for key in ("cli.help.vendor_test", "cli.help.vendor_copy", "cli.vendor.usage_test", "cli.vendor.done_test", "vendor.copy"):
            for lang in ("es", "en"):
                self.assertNotEqual(t(key, lang), key, (key, lang))


if __name__ == "__main__":
    unittest.main()
