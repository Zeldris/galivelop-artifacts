# gart-H6: catálogo es/en y CLI

**Estado:** hecho (2026-11-29) · **Rama:** `claude/gart-H12` · **Plan:** DDD §3 (Presentation), §5 (inv. 5), §6 (CLI) · **Decisiones:** Q-32 a, Q-33 a, Q-34 a, Q-35 a, Q-36 a

## Objetivo

Los códigos estables de gart tienen texto en español y en inglés, y `python3 -m gart` da las órdenes de §6 menos
`vendor` (gart-H11), con salida de texto en los dos idiomas o JSON.

## Forma

### Catálogo (Q-32 a, Q-33 a, Q-34 a)

- **`gart/locales/es.json` y `gart/locales/en.json`**: objetos JSON planos `{clave: texto}`, marcadores de
  `str.format` (`{path}`, `{name}`…). Claves:
  - `schema.<code>` para cada código de `schema.CODES` (también `schema.ref.*`). Los textos de los que ya existen en
    gimg/gvoice/gdev (`gimg/locales/*.json` en galivelop-image-generator) se copian tal cual, con los marcadores de los
    `params` de gart;
  - el `.code` tal cual para las excepciones: `canon.*`, `kind_id.*`, `migrate.*` (`MIGRATE_CODES`);
  - `cli.*` para los textos de la CLI (ayuda, cabeceras, «válido»…).
- **`gart/i18n.py`**: `LANGS = ("es", "en")`; `default_lang()`: `GART_LANG`, luego `LC_ALL`/`LC_MESSAGES`/`LANG`
  (empieza por `es` → `es`), por defecto `en`; `t(key, lang=None, **params)`: clave que falta en el idioma → la del
  `en`; si tampoco, la clave; `format_error(err, lang=None)`: un `ValidationError` con `schema.<code>` y
  `path=err.path or "/"` más sus `params`; una `CanonError`, `KindIdError` o `MigrationError` con su `.code` y sus
  `.params` (más `path`/`text`/`step` según el tipo). Catálogos cargados una vez (caché), solo con la biblioteca
  estándar.
- **`.params`** (dict, por defecto `{}`, argumento con nombre al final: la firma actual no se rompe) en `CanonError`,
  `KindIdError` y `MigrationError`, con lo que el texto inglés actual dice (p. ej. `key` en `canon.duplicate_key`,
  `to` en `migrate.*`). `SchemaError` sigue sin código y en inglés (pendiente si un consumidor lo pide).
- **Inv. 5** en un test: mismas claves en es y en, mismos marcadores por clave, y cada código de `CODES`,
  `MIGRATE_CODES`, `canon.*` y `kind_id.*` que el código puede lanzar tiene su clave.

### CLI (Q-35 a, Q-36 a)

`gart/cli.py` con `main(argv=None) -> int` y `gart/__main__.py` (`sys.exit(main())`). Opciones comunes: `--schemas
DIR` (por defecto la carpeta `gart/schemas` del paquete), `--lang es|en` (se lee antes de montar el parser, para que
la ayuda salga en ese idioma), `--json`. Resultados a stdout, errores a stderr. Salida: 0 bien, 1 datos inválidos o
comprobación fallida, 2 uso, `SchemaError` o fallo al importar las migraciones.

| Orden | Qué hace |
|---|---|
| `validate <archivo>` | `loads_strict`, `kind` del artefacto, `Registry.validate`; una línea por error (`format_error`) |
| `migrate <archivo> --to <kind> [--migrations modulo:NOMBRE]` | importa el `Migrations` nombrado (Q-36 a; nunca de la carpeta de esquemas), `migrate`, imprime el resultado como JSON; sin `--migrations`, un paso que falta es `migrate.missing` |
| `list` | `Registry.kinds()`, uno por línea |
| `show <kind>` | el esquema, como JSON |
| `hash <archivo> [--bytes]` | `content_hash` del JSON leído con `loads_strict`; con `--bytes`, `file_hash` |
| `ref <archivo>` | `artifact_ref`, como JSON |
| `fingerprints [--write\|--check]` | imprime las huellas; `--write` escribe `fingerprints.json` de la carpeta tras cargar con `check_schema` todos los esquemas (pendiente de la revisión de gart-H4); `--check` corre `Registry.check()` |

## Pasos

1. [x] Catálogo: `tests/test_i18n.py` en rojo, `gart/i18n.py`, `gart/locales/*.json`, `.params` en las excepciones;
   los `format_error` saltados de `tests/copies/` (`# gart-H6`) pasan contra `gart.i18n.format_error` donde el texto
   coincide.
2. [x] CLI: `tests/test_cli.py` en rojo (`main([...])` de cada orden en es y en, códigos de salida, `--json`, ayuda
   en los dos idiomas), `gart/cli.py`, `gart/__main__.py`.
3. [x] DDD §6 y GLOSSARY si cambia algo; README o docstring de `gart/cli.py` con las órdenes.

## Fuera

`gart vendor` (gart-H11); códigos y textos de `SchemaError`; empaquetado (`pyproject`).

## Comprobar

El check del proyecto; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).

Revisión del bloque (2026-11-29): 3 medios arreglados (`kind_id.format` sin `pattern`, `hash --bytes` de binarios, `fingerprints --write` sin permiso; clave `cli.write_failed`), 5 leves y 1 a decidir en `docs/records/pending.md`.
