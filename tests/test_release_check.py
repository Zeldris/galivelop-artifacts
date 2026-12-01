"""`scripts/release_check.py`: the tag must be `v` + `gart.__version__` and a published table must be the same (gart-H11, Q-43)."""

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import gart
from gart.vendor import vendor_package

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "release_check.py"
_spec = importlib.util.spec_from_file_location("release_check", SCRIPT)
release_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(release_check)


def fresh_table():
    """The bytes of the `VENDOR.json` that `vendor_package` makes now."""
    with tempfile.TemporaryDirectory() as tmp:
        vendor_package(tmp)
        return (Path(tmp) / "gart" / "VENDOR.json").read_bytes()


def run(*argv):
    done = subprocess.run([sys.executable, str(SCRIPT), *argv], capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout, done.stderr


class ReleaseCheckTest(unittest.TestCase):
    def test_matching_tag(self):
        code, out, err = run("--tag", f"v{gart.__version__}")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("fine", out)

    def test_other_tag_names_version_and_tag(self):
        for tag in ("v9.9.9", gart.__version__, "v0.1.0-rc1"):
            code, out, err = run("--tag", tag)
            self.assertEqual((code, out), (1, ""), tag)
            self.assertIn(f"the tag {tag} does not match gart.__version__ {gart.__version__}", err)

    def test_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            table, releases = tmp / "VENDOR.json", tmp / "releases"
            table.write_text('{"a": 1}\n', encoding="utf-8")
            tag = f"v{gart.__version__}"
            self.assertEqual(run("--tag", tag, "--table", str(table), "--releases", str(releases))[0], 0)  # none published
            releases.mkdir()
            published = releases / f"{gart.__version__}.vendor.json"
            published.write_text('{"a": 1}\n', encoding="utf-8")
            self.assertEqual(run("--tag", tag, "--table", str(table), "--releases", str(releases))[0], 0)
            published.write_text('{"a": 2}\n', encoding="utf-8")
            code, out, err = run("--tag", tag, "--table", str(table), "--releases", str(releases))
            self.assertEqual(code, 1)
            self.assertIn(f"{published} differs", err)

    def test_unreadable_table_and_usage(self):
        code, out, err = run("--tag", f"v{gart.__version__}", "--table", "/no/such/file")
        self.assertEqual(code, 2)
        self.assertIn("cannot read /no/such/file", err)
        self.assertEqual(run()[0], 2)

    def test_the_real_table_of_this_version_matches_if_published(self):
        published = ROOT / "docs" / "releases" / f"{gart.__version__}.vendor.json"
        if not published.exists():
            self.skipTest("not published yet: the CI creates it on the tag")
        self.assertEqual(run("--tag", f"v{gart.__version__}", "--table", str(published))[0], 0)


class PublishedTest(unittest.TestCase):
    """The tables are committed after their tag, so a test, not the CI of the tag, compares them (gart-H11)."""

    def test_the_published_tables_of_this_repo(self):
        problems = release_check.check_published(ROOT / "docs" / "releases", gart.__version__, fresh_table())
        self.assertEqual(problems, [])

    def test_no_folder_or_no_tables_is_fine(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(release_check.check_published(Path(tmp) / "none", gart.__version__, b"x"), [])
            (Path(tmp) / "README.md").write_text("x", encoding="utf-8")
            self.assertEqual(release_check.check_published(Path(tmp), gart.__version__, b"x"), [])

    def test_table_of_this_version_must_be_the_same(self):
        table = fresh_table()
        with tempfile.TemporaryDirectory() as tmp:
            published = Path(tmp) / f"{gart.__version__}.vendor.json"
            published.write_bytes(table)
            self.assertEqual(release_check.check_published(Path(tmp), gart.__version__, table), [])
            published.write_bytes(table.replace(b'"role": "package"', b'"role": "foreign"'))
            self.assertEqual(release_check.check_published(Path(tmp), gart.__version__, table),
                             [f"{published} differs from the table that `gart vendor` makes now for version {gart.__version__}"])

    def test_table_of_another_version_must_be_a_valid_vendor_table(self):
        table = fresh_table()
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "0.0.1.vendor.json"
            old.write_bytes(table.replace(gart.__version__.encode(), b"0.0.1"))
            self.assertEqual(release_check.check_published(Path(tmp), gart.__version__, table), [])
            old.write_text('{"kind": "gart.vendor/0"}', encoding="utf-8")
            problems = release_check.check_published(Path(tmp), gart.__version__, table)
            self.assertEqual(len(problems), 1)
            self.assertIn(f"{old}: not a valid gart.vendor/0", problems[0])
            self.assertIn("required", problems[0])
            old.write_text("{", encoding="utf-8")
            self.assertIn(f"{old}: not a valid gart.vendor/0", release_check.check_published(Path(tmp), gart.__version__, table)[0])


if __name__ == "__main__":
    unittest.main()
