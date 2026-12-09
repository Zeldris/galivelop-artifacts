# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each version has its vendor table in
`docs/releases/<version>.vendor.json` (CI stores it on the tag; a vendored copy is compared with it).

## [0.2.0] - unreleased

Vendor table: `docs/releases/0.2.0.vendor.json` (CI will create it on the tag `v0.2.0`).

### Fixed

- `gart/canon.py` (gart-H16): objects are read from what the `dict` holds, and keys that are `str` subclasses become
  plain `str` (two that end up equal are `canon.duplicate_key`). A huge integer gives `canon.int_range` (or `canon.type`
  as a key) instead of `ValueError`, and is described by its bit length. The docstring says that a lone surrogate in a
  key is reported with the path of the parent object.
- `gart/schema.py` (gart-H13): instances nested deeper than 256 levels, or schemas that recurse more than 768 calls,
  give `depth` instead of `RecursionError`. `pattern` translates `.`, `\s`/`\S`, `[]` and `[^]` as ECMA-262 does. A NaN
  or infinity anywhere in the instance is a `type` error (and the only one). No duplicate errors. `check_schema`
  rejects `$ref` cycles through `allOf`/`if`/`then`/`else` and repeated names in `dependentRequired`, and its shape
  error names the bad entry.

## [0.1.0] - 2026-12-02

Vendor table: [`docs/releases/0.1.0.vendor.json`](docs/releases/0.1.0.vendor.json) (CI creates it on the tag `v0.1.0`).

### Added

- Schema language, validation with stable error codes and English/Spanish messages, `KindId`, canonical JSON and
  content hashes.
- `ArtifactRef` references, migrations between versions of a `kind`, and fingerprints (`fingerprints.json`).
- CLI `python3 -m gart`: `validate`, `migrate`, `list`, `show`, `hash`, `ref`, `fingerprints`, `vendor` and `--owner`.
- Namespaces (`gart/namespaces.json`) and the rule that each repo only publishes its own (invariant 12).
- Vendoring kit (invariant 11): `gart vendor` (the package and foreign schemas, `--update`), `gart vendor --check`,
  `gart vendor --test` and the template of the consumer's test (`gart/templates/test_vendor.py.tmpl`, stdlib only).
