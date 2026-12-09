# galivelop-artifacts (`gart`)

A small, **stdlib-only** Python library (Python ≥ 3.10) to define, validate and migrate **versioned JSON artifacts**.
It is the shared contract between the Galivelop repositories: each repo publishes the schemas of the artifacts it
produces, and the others validate what they receive against them.

- **Schemas:** a subset of JSON Schema, one file per kind, with stable error codes and messages in English or Spanish.
- **Kinds:** every artifact names its kind and version in a `kind` field, such as `"kind": "demo.note/1"`.
- **Migrations:** step-by-step upgrades from `/n` to `/n+1`, and every step is validated.
- **Canonical JSON and content hashes:** `sha256:<hex>` over a canonical encoding, so the same content always gets the
  same hash.
- **References and fingerprints:** `ArtifactRef` (kind + hash) to point at an artifact, and fingerprints that lock
  stable schemas so they cannot change silently.
- **Vendoring kit:** consumers copy `gart` into their repo, so it is not installed as a dependency, and a generated test
  checks that the copy has not drifted.

## Quick start

No installation: clone the repo and run the CLI from its root, or vendor the package into your project (see below).

A schema file in a folder of schemas, e.g. `schemas/note.schema.json`:

```json
{
  "$id": "demo.note/1",
  "type": "object",
  "additionalProperties": false,
  "required": ["kind", "title"],
  "properties": {
    "kind": {"const": "demo.note/1"},
    "title": {"type": "string", "minLength": 1}
  }
}
```

From the command line:

```console
$ python3 -m gart --schemas schemas list
demo.note/1
$ python3 -m gart --schemas schemas validate note.json
valid
$ python3 -m gart --schemas schemas validate bad.json
/title: must be of type string
$ python3 -m gart hash note.json
sha256:1a486aa7ff8af379385fa57d8b2be474025e86073756f7c3b15bd26619fbcd5f
```

From Python:

```python
import json
from gart import Registry, content_hash, format_error

registry = Registry("schemas")
artifact = json.load(open("note.json", encoding="utf-8"))

for error in registry.validate(artifact, "demo.note/1"):
    print(format_error(error, "en"))

print(content_hash(artifact))
```

`validate` exits with 0 when the artifact is valid and 1 when it is not. Other commands: `migrate`, `show`, `ref`,
`fingerprints` and `vendor`; `python3 -m gart <command> --help` lists their options. `--json` prints machine-readable
output, and `--lang en|es` (or `GART_LANG`) picks the language of the messages.

## Vendoring `gart` into a consumer

```console
$ python3 -m gart vendor vendor/                                         # copies gart to vendor/gart/ with its VENDOR.json
$ python3 -m gart vendor --check vendor/gart                             # exit 1 if the copy differs from VENDOR.json
$ python3 -m gart vendor --test tests/test_vendor.py --copy ../vendor/gart  # writes a stdlib-only test of the copy
```

`vendor --update` refreshes an existing copy. `vendor --foreign DIR --source REPO --version X` copies another repo's
schemas instead of the package. Each release also publishes its vendor table (`docs/releases/<version>.vendor.json`) so
a copy can be compared with it.

## Development

```console
$ python3 -m unittest discover -s tests -t .
```

The changelog is in [`CHANGELOG.md`](CHANGELOG.md). The internal design notes, decision records and working docs
under `docs/` are written in Spanish.

## License

[MIT](LICENSE).
