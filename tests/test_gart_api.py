"""scripts/gart_api.py: compact public API map of gart."""

import re
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "gart_api.py"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


class GartApiTest(unittest.TestCase):
    def test_schema_map(self):
        r = run("schema")
        self.assertEqual(r.returncode, 0)
        self.assertIn("## gart/schema.py", r.stdout)
        self.assertIn("def check_schema(schema: Any, registry: Any=None) -> None", r.stdout)
        codes = [l for l in r.stdout.splitlines() if l.startswith("CODES:")]
        self.assertEqual(len(codes), 1)
        self.assertNotIn("## gart/registry.py", r.stdout)

    def test_no_private_names(self):
        r = run()
        self.assertEqual(r.returncode, 0)
        self.assertTrue(r.stdout)
        for l in r.stdout.splitlines():
            self.assertIsNone(re.search(r"\b(def|class) _(?!_init__)", l), l)

    def test_decorators_and_fields(self):
        out = run("kind_id").stdout
        self.assertIn("@property def stable(", out)
        self.assertIn("  namespace:", out)
        lines = run("schema").stdout.splitlines()
        i = next(k for k, l in enumerate(lines) if l.startswith("class ValidationError(NamedTuple)"))
        self.assertTrue(lines[i + 1].startswith("  path:"), lines[i + 1])

    def test_max_line(self):
        for l in run().stdout.splitlines():
            if " — " in l and l.endswith("..."):
                self.assertLessEqual(len(l), 160)

    def test_unknown_module(self):
        r = run("nope")
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown module 'nope'", r.stderr)

    def test_short(self):
        r = run()
        self.assertEqual(r.returncode, 0)
        self.assertIn("MIGRATE_CODES:", r.stdout)
        self.assertLess(len(r.stdout), 12000)


if __name__ == "__main__":
    unittest.main()
