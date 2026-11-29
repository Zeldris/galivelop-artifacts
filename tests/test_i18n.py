"""gart.i18n: the es/en catalog and `format_error` (gart-H6 step 1, DDD invariant 5)."""

import re
import string
import unittest
from pathlib import Path
from unittest import mock

import gart
from gart import i18n
from gart.canon import CanonError, loads_strict
from gart.i18n import default_lang, format_error, t
from gart.kind_id import PATTERN, KindId, KindIdError
from gart.migrate import MIGRATE_CODES, Migrations, MigrationError, migrate
from gart.registry import Registry
from gart.schema import CODES, validate

SRC = Path(gart.__file__).parent


def markers(text):
    return sorted({f for _, f, _, _ in string.Formatter().parse(text) if f})


class FormatErrorTest(unittest.TestCase):
    def test_required_es_en(self):
        err = validate({}, {"required": ["a"]})[0]
        self.assertEqual(format_error(err, "en"), '/: missing required property "a"')
        self.assertEqual(format_error(err, "es"), "/: falta la propiedad obligatoria «a»")

    def test_type_with_path(self):
        err = validate({"a": 1}, {"properties": {"a": {"type": "string"}}})[0]
        self.assertEqual(format_error(err, "en"), "/a: must be of type string")
        self.assertEqual(format_error(err, "es"), "/a: debe ser de tipo string")

    def test_canon_duplicate_key(self):
        with self.assertRaises(CanonError) as cm:
            loads_strict('{"a": 1, "a": 2}')
        self.assertEqual(cm.exception.params, {"key": "a"})
        self.assertEqual(format_error(cm.exception, "en"), 'duplicate object key "a"')
        self.assertEqual(format_error(cm.exception, "es"), "clave de objeto duplicada «a»")

    def test_canon_with_path(self):
        with self.assertRaises(CanonError) as cm:
            gart.canonical_bytes({"a": float("nan")})
        self.assertEqual(format_error(cm.exception, "en"), "/a: NaN is not allowed")

    def test_kind_id_format(self):
        with self.assertRaises(KindIdError) as cm:
            KindId.parse("Bad")
        self.assertIn("not a valid kind id: 'Bad'", format_error(cm.exception, "en"))
        self.assertIn("no es un identificador de kind válido: 'Bad'", format_error(cm.exception, "es"))

    def test_kind_id_type(self):
        with self.assertRaises(KindIdError) as cm:
            KindId.parse(5)
        self.assertEqual(format_error(cm.exception, "en"), "a kind id must be a string: 5")

    def test_migrate_missing_with_step(self):
        reg = Registry(SRC / "schemas")
        art = {"kind": "gart.common/0"}
        with mock.patch.object(Registry, "validate", return_value=[]):
            with self.assertRaises(MigrationError) as cm:
                migrate(art, "gart.common/2", reg, Migrations({}))
        self.assertEqual(cm.exception.code, "migrate.missing")
        self.assertEqual(format_error(cm.exception, "en"), 'no migration for "gart.common/0"')
        self.assertEqual(format_error(cm.exception, "es"), "falta la migración de «gart.common/0»")

    def test_params_that_do_not_fit_never_raise(self):
        err = MigrationError("migrate.missing", "x", step=None)  # step becomes ""
        self.assertEqual(format_error(err, "en"), 'no migration for ""')
        bad = CanonError("canon.duplicate_key", "x")  # no `key` param: the template comes back as it is
        self.assertEqual(format_error(bad, "en"), 'duplicate object key "{key}"')
        self.assertEqual(t("schema.required", "en", path="/"), '/: missing required property "{name}"')

    def test_kind_id_format_fills_every_marker(self):
        cases = {
            "version": lambda: KindId("a.b", "c", True),
            "round-trip": lambda: KindId("a.b", "c", 1),
            "digits": lambda: KindId.parse("a.b/" + "1" * 5000),
        }
        for name, build in cases.items():
            for lang in ("es", "en"):
                with self.subTest(case=name, lang=lang):
                    with self.assertRaises(KindIdError) as cm:
                        build()
                    self.assertEqual(cm.exception.params, {"pattern": PATTERN})
                    text = format_error(cm.exception, lang)
                    self.assertNotIn("{", text)
                    self.assertIn(PATTERN, text)

    def test_params_default_is_a_new_dict(self):
        a, b = CanonError("canon.nan", "x"), CanonError("canon.nan", "x")
        a.params["k"] = 1
        self.assertEqual(b.params, {})


class LangTest(unittest.TestCase):
    def test_default_lang(self):
        with mock.patch.dict("os.environ", {"GART_LANG": "es", "LANG": "en_US.UTF-8"}, clear=True):
            self.assertEqual(default_lang(), "es")
        with mock.patch.dict("os.environ", {"LANG": "es_ES.UTF-8"}, clear=True):
            self.assertEqual(default_lang(), "es")
        with mock.patch.dict("os.environ", {"LANG": "de_DE.UTF-8"}, clear=True):
            self.assertEqual(default_lang(), "en")
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertEqual(default_lang(), "en")

    def test_t_uses_default_lang(self):
        with mock.patch.dict("os.environ", {"GART_LANG": "es"}, clear=True):
            self.assertEqual(t("canon.nan"), "NaN no está permitido")

    def test_unknown_key_is_the_key(self):
        self.assertEqual(t("no.such.key", "es"), "no.such.key")

    def test_key_missing_in_lang_falls_back_to_en(self):
        with mock.patch.dict(i18n._catalog("es"), clear=False) as es:
            del es["canon.nan"]
            self.assertEqual(t("canon.nan", "es"), "NaN is not allowed")


class CatalogInvariantTest(unittest.TestCase):  # DDD invariant 5
    def test_same_keys_and_markers(self):
        es, en = i18n._catalog("es"), i18n._catalog("en")
        self.assertEqual(sorted(es), sorted(en))
        for key in en:
            self.assertEqual(markers(es[key]), markers(en[key]), key)

    def test_every_code_has_a_key(self):
        needed = {"schema." + c for c in CODES} | set(MIGRATE_CODES)
        for name in ("canon.py", "kind_id.py"):
            needed |= set(re.findall(r'"((?:canon|kind_id)\.[a-z_]+)"', (SRC / name).read_text()))
        self.assertIn("canon.duplicate_key", needed)
        self.assertIn("kind_id.format", needed)
        for lang in i18n.LANGS:
            self.assertEqual(sorted(needed - set(i18n._catalog(lang))), [], lang)


if __name__ == "__main__":
    unittest.main()
