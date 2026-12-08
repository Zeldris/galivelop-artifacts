# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- Comprobar los vectores canónicos (inv. 9) en macOS, Windows y la Deck al cerrar gart-H9: lo hace la persona en cada máquina
- gart-H3 (leve): oi informa `additionalProperties` en la ruta del objeto (`$`, param `property`) y gart en la de la clave sobrante (`/z`, `name`); falta su fila en `gart.diff/0` o ampliar N3
- gart-H4 (leve): las copias no traen `fingerprints.json` (gdev tiene `gdev.event/1`, estable): `Registry.check()` sobre ellas falla hasta que gart-H7/H8 lo generen; `test_real_schemas.py` comprueba hoy la validez de cada esquema, no las huellas
- gart-H10 revisión (leve): `Timestamp` de gart.common/0 solo comprueba la forma (`2026-13-45T25:61:99Z` pasa); acotar mes, día, hora, minuto y segundo o decirlo en su `$comment`
- gart-H5, leve: `migrate` no comprueba que la salida de cada paso sea JSON canónico (un `datetime` o claves int pasan donde el esquema deja abierto y fallan luego en `content_hash`); y devuelve el objeto de la función sin copiarlo
- gart-H16 revisión (leve, anterior): `_key_text` solo captura `ValueError`: una clave tupla anidada 100000 veces da `RecursionError` en `canonical_bytes` y `verify_ref`, y un `__repr__` que lance se escapa; capturar `Exception` y devolver `<tipo>` (`gart/canon.py`)
- gart-H16 revisión (leve, anterior): `artifact_ref`/`verify_ref` leen `kind` con `get`/`[]` y el hash con lo guardado; un `dict` subclase da referencia con un `kind` que no es el hasheado (`gart/ref.py`)
- gart-H16 (leve, fuera de alcance): `validate` lanza `ValueError` normal con un entero de más de 4300 cifras en `const` o `type` (`gart/schema.py`)
- gart-H16 (aviso): los valores subclase de `str`, `int`, `float`, `list` y `tuple` se leen con sus métodos redefinidos (`gart/canon.py`)
- gart-H6 (leve): `canon.type` lleva en `{detail}` el motivo en inglés (tres motivos bajo un código), así que el texto en español mezcla idiomas; partirlo en códigos propios si un consumidor lo muestra a personas
- gart-H6 revisión (leve): `fingerprints --check` devuelve 1 también con un esquema inválido o un kind duplicado (`SchemaError` de `registry.check()`), mientras `show`/`validate`/`--write` dan 2; cargar cada esquema antes de `check()` o documentarlo (`gart/cli.py`)
- gart-H6 revisión (leve): `getattr(args, "schemas", None) or DEFAULT_SCHEMAS` toma `--schemas ""` como ausente y `fingerprints --write --schemas "$UNSET"` reescribiría el `fingerprints.json` del paquete; comparar con `is None` (`gart/cli.py`)
- gart-H6 revisión (leve): un módulo de `--migrations` que hace `sys.exit()` al importarse termina el proceso sin mensaje (`except Exception` no captura `SystemExit`); capturarlo como `cli.migrations_import` con salida 2
- gart-H6 revisión (leve): `verify_ref` pone `actual: None` cuando el artefacto no es canónico y `schema.ref.hash_mismatch` dice «hashes to "None"»; texto o código propio para ese caso
- gart-H6 revisión (a decidir): `format_error` de un `ValidationError` imprime `/` tanto para la raíz como para la clave `""` de la raíz (`err.path or "/"`, como pidió la ficha)
- gart_api revisión (leve): no muestra `__all__` ni las reexportaciones de `gart/__init__.py` (la superficie del `import gart`)
- gart_api revisión (leve): la forma `A_CODES, B_CODES = (...), (...)` no se imprime y los valores no texto de un `*CODES` se descartan sin aviso
- gart_api revisión (leve): `./gart/schema.py`, una ruta absoluta o `gart\schema.py` dan «unknown module»; `schema schema` imprime dos veces (normalizar con `Path(a).stem` y `dict.fromkeys`)
- gart_api revisión (leve): sin test de la rama `frozenset(...)` (hoy muerta) y un `SyntaxError` en un módulo de gart sale como traza; capturarlo con `gart_api: cannot parse ...` y salida 1
- gart-H11 revisión (leve): `gart.vendor.0` y `gart.namespaces.0` no tienen `$id`, así que `gart validate VENDOR.json` da «unknown schema» y `gart list` no los muestra (`gart.diff/0` igual)
- gart-H11 revisión (leve): `vendor`, `hash` y `ref` aceptan `--owner` y `--schemas` y los ignoran; error de uso si se pasan a una orden sin `Registry`
- gart-H11 revisión (leve): `release_check.py` con una tabla publicada ilegible lanza traza y sale 1 (se confunde con «difiere»); capturar `OSError` y salir 2
- gart-H11 revisión (leve): un `|` o un salto de línea en `repo` o `description` rompe la fila de `docs/namespaces.md`; escapar en `scripts/namespaces_page.py`
- gart-H11 revisión (leve): el test de `docs/namespaces.md` escribe en el archivo versionado y confía en `addCleanup`; que el script acepte la ruta de la página y el test use una copia temporal
- gart-H11 (aviso): con `owner`, un esquema con nombre `a.b.…` cuyo primer segmento no es el owner ya no carga (p. ej. `company.list.input` con `--owner gdev`); si un consumidor nombra así sus archivos, relajar la regla al comprobar el namespace solo cuando el stem empieza por un namespace de la tabla
- gart-H15 revisión de v/0.1.0 (leve): en `gart/vendor.py:117-123` (`_install`), si fallan `os.replace(tmp, final)` y el rollback, el `finally` borra `tmp.parent` con la copia vieja (`old`) y se pierde la copia vendida; no borrar `tmp.parent` si el rollback falla y avisar con `vendor.io` con la ruta de `old`
- gart-H15 revisión de v/0.1.0 (aviso): `Registry` ignora los symlinks de la carpeta de esquemas sin avisar; una copia vendida con enlaces simbólicos dejaría de listar esos esquemas
- gart-H13 revisión (leve): el SchemaError de un `pattern` inválido da la posición dentro del patrón traducido, no del original (`[\s-a]` da «bad character range \U-a at position 132»); dar el error sin posición o con la del original
- gart-H13 revisión (leve): `check_schema` (`_check` y `walk`) recurre sin límite sobre el propio esquema: mil `allOf` anidados dan RecursionError, no SchemaError (anterior a gart-H13)
- gart-H13 revisión (leve): el texto de `copies` de las filas N4, N5 y N6 de `docs/records/gart.diff.json` se escribió leyendo gart, sin abrir gimg, gvoice, gdev ni oi; comprobarlo contra sus `schema.py`
- flujo (leve, propuesta a Galivelop-workflow, 2026-12-08): `doctor.py` da WARN «skill prefix» por `gvsd-inbox` y `gvsd-send`, que instala `gvsd.py skills-install` con ese nombre; el doctor debería reconocerlas como skills de gvsd (marca `gvsd-skill:`) y no pedir el prefijo `gart-`
