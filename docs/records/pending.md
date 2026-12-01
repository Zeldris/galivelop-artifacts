# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- Comprobar los vectores canónicos (inv. 9) en macOS, Windows y la Deck al cerrar gart-H9: lo hace la persona en cada máquina
- gart-H2: instancias muy anidadas dan RecursionError (900 niveles); límite de profundidad con error propio o documentarlo
- gart-H2: `_ecma_pattern` solo traduce `$` (`[]x]`, `\s`, `.` difieren de ECMA-262)
- gart-H2: un NaN en la instancia pasa `minimum` si el esquema no tiene `type` (lo cierra `loads_strict` en gart-H9 o una comprobación en `validate`)
- gart-H2: un `required` repetido por `$ref` y su hermano da errores duplicados
- gart-H12 (leve): una surrogate suelta en una clave se informa con la ruta del objeto padre, no la de la clave (`tests/test_canon.py:73` lo fija); o `_pointer(path, key)` o cambiar el docstring
- gart-H12 (leve): claves subclase de `str` y `dict` con `__getitem__` redefinido no se normalizan (claves duplicadas emitidas); normalizar a `str` puro, rechazar duplicados y leer con `dict.items(value)`
- gart-H3 (leve): oi informa `additionalProperties` en la ruta del objeto (`$`, param `property`) y gart en la de la clave sobrante (`/z`, `name`); falta su fila en `gart.diff/0` o ampliar N3
- gart-H3 revisión (leve): `_check_ref` (`gart/schema.py:159`) no ve ciclos que pasan por `allOf`/`if`/`then`/`else` (`{"if":{"type":"string"},"then":{"$ref":"#"}}` pasa `check_schema` y falla en `validate("x")`); como gvoice, y `tests/copies/test_gvoice.py:228` lo fija: arreglarlo pide fila `stricter` en `gart.diff/0`
- gart-H3 revisión (leve): `dependentRequired` admite nombres repetidos en una lista (errores duplicados); rechazar `len(set(v)) != len(v)`
- gart-H3 revisión (leve): el error de forma de `dependentRequired` nombra `#/dependentRequired` y no la entrada mala (`#/dependentRequired/bad`)
- gart-H4 (leve): `Registry._refs` (`gart/registry.py`) toma como `$ref` una cadena bajo la clave `$ref` dentro de `const`/`enum`/`default`/`examples`, y el fingerprint o `fingerprint()` pueden fallar con «unresolved» por un dato; recorrer solo posiciones de esquema
- gart-H4 (leve): las copias no traen `fingerprints.json` (gdev tiene `gdev.event/1`, estable): `Registry.check()` sobre ellas falla hasta que gart-H7/H8 lo generen; `test_real_schemas.py` comprueba hoy la validez de cada esquema, no las huellas
- gart-H4 revisión (leve): `Registry` sigue symlinks al listar y leer (`gart/registry.py:36,51`): `common.schema.json -> ../out/x.json` pasa la guarda «leaves the schemas folder»; excluir `is_symlink()` o exigir `resolve().parent == folder.resolve()`, con test
- gart-H4 revisión (leve): `fingerprint()`/`fingerprints()` huellan el cierre sin comprobarlo con `check_schema` (un estable con palabra desconocida da huella); `gart fingerprints --write` (gart-H6) ya carga con `check_schema` todos los esquemas de la carpeta antes de escribir; falta que `fingerprint()`/`fingerprints()` lo hagan por sí mismos; `schema('a')` tampoco comprueba lo de un hermano que `a` no alcanza, aunque entra en su huella
- gart-H4 revisión (leve): `Registry.sibling()` es público y entrega el objeto de la caché; renombrar a `_sibling` o documentar que no se muta
- gart-H4 revisión (leve): la regla del nombre de archivo está dos veces (`_FILE_NAME` en `gart/schema.py:223`, `_NAME`+`SUFFIX` en `gart/registry.py`); definirla en un sitio
- gart-H4 revisión (leve): `tests/copies/test_gdev.py:208` compara `reg._folder` con la misma expresión con que se construyó; comprobar un esquema conocido de gdev en `reg.names()`
- gart-H10 revisión (leve): `Timestamp` de gart.common/0 solo comprueba la forma (`2026-13-45T25:61:99Z` pasa); acotar mes, día, hora, minuto y segundo o decirlo en su `$comment`
- gart-H5, leve: `migrate` no comprueba que la salida de cada paso sea JSON canónico (un `datetime` o claves int pasan donde el esquema deja abierto y fallan luego en `content_hash`); y devuelve el objeto de la función sin copiarlo
- gart-H6 (leve): `canon.type` lleva en `{detail}` el motivo en inglés (tres motivos bajo un código), así que el texto en español mezcla idiomas; partirlo en códigos propios si un consumidor lo muestra a personas
- gart-H6 revisión (leve): `fingerprints --check` devuelve 1 también con un esquema inválido o un kind duplicado (`SchemaError` de `registry.check()`), mientras `show`/`validate`/`--write` dan 2; cargar cada esquema antes de `check()` o documentarlo (`gart/cli.py`)
- gart-H6 revisión (leve): `getattr(args, "schemas", None) or DEFAULT_SCHEMAS` toma `--schemas ""` como ausente y `fingerprints --write --schemas "$UNSET"` reescribiría el `fingerprints.json` del paquete; comparar con `is None` (`gart/cli.py`)
- gart-H6 revisión (leve): un módulo de `--migrations` que hace `sys.exit()` al importarse termina el proceso sin mensaje (`except Exception` no captura `SystemExit`); capturarlo como `cli.migrations_import` con salida 2
- gart-H6 revisión (leve): `verify_ref` pone `actual: None` cuando el artefacto no es canónico y `schema.ref.hash_mismatch` dice «hashes to "None"»; texto o código propio para ese caso
- gart-H6 revisión (leve, anterior al bloque): `_check_int` hace `str(value)` de un entero de más de 4300 cifras y sale un `ValueError` normal en vez de `CanonError`; describir el valor por su longitud en bits o recortado (`gart/canon.py`)
- gart-H6 revisión (a decidir): `format_error` de un `ValidationError` imprime `/` tanto para la raíz como para la clave `""` de la raíz (`err.path or "/"`, como pidió la ficha)
- gart_api revisión (leve): no muestra `__all__` ni las reexportaciones de `gart/__init__.py` (la superficie del `import gart`)
- gart_api revisión (leve): la forma `A_CODES, B_CODES = (...), (...)` no se imprime y los valores no texto de un `*CODES` se descartan sin aviso
- gart_api revisión (leve): `./gart/schema.py`, una ruta absoluta o `gart\schema.py` dan «unknown module»; `schema schema` imprime dos veces (normalizar con `Path(a).stem` y `dict.fromkeys`)
- gart_api revisión (leve): sin test de la rama `frozenset(...)` (hoy muerta) y un `SyntaxError` en un módulo de gart sale como traza; capturarlo con `gart_api: cannot parse ...` y salida 1
- gart-H11 revisión (leve): `--update` borra la copia vieja con `rmtree` antes de `os.replace` (`gart/vendor.py`); si algo falla a medias queda sin copia; renombrar a un respaldo, reemplazar y borrar el respaldo solo si todo fue bien
- gart-H11 revisión (leve): `gart.vendor.0` y `gart.namespaces.0` no tienen `$id`, así que `gart validate VENDOR.json` da «unknown schema» y `gart list` no los muestra (`gart.diff/0` igual)
- gart-H11 revisión (leve): `--source gart` (o `GART`) manda la copia ajena a `<dest>/gart` y con `--update` pisa la del paquete; rechazar `source.lower() == "gart"` con `vendor.source`
- gart-H11 revisión (leve): `--test` hacia una carpeta da `vendor.not_dir` («no es una carpeta»), al revés del problema; código `vendor.not_file`
- gart-H11 revisión (leve): `write_vendor_test` con `--update` sobre un symlink escribe en su destino, que puede estar fuera del repo; rechazar el symlink como `_install`
- gart-H11 revisión (leve): `write_vendor_test(path, [])` escribe un test con `COPIES = []` que siempre falla; `vendor.copy` con la lista vacía
- gart-H11 revisión (leve): `vendor`, `hash` y `ref` aceptan `--owner` y `--schemas` y los ignoran; error de uso si se pasan a una orden sin `Registry`
- gart-H11 revisión (leve): `release_check.py` con una tabla publicada ilegible lanza traza y sale 1 (se confunde con «difiere»); capturar `OSError` y salir 2
- gart-H11 revisión (leve): un `|` o un salto de línea en `repo` o `description` rompe la fila de `docs/namespaces.md`; escapar en `scripts/namespaces_page.py`
- gart-H11 revisión (leve): el test de `docs/namespaces.md` escribe en el archivo versionado y confía en `addCleanup`; que el script acepte la ruta de la página y el test use una copia temporal
- gart-H11 (aviso): con `owner`, un esquema con nombre `a.b.…` cuyo primer segmento no es el owner ya no carga (p. ej. `company.list.input` con `--owner gdev`); si un consumidor nombra así sus archivos, relajar la regla al comprobar el namespace solo cuando el stem empieza por un namespace de la tabla
