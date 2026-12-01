"""`scripts/release_check.py`: the tag must be `v` + `gart.__version__` and a published table must be the same (gart-H11, Q-43)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import gart

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "release_check.py"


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


if __name__ == "__main__":
    unittest.main()
