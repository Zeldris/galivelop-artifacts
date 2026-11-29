# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- Comprobar los vectores canónicos (inv. 9) en macOS, Windows y la Deck al cerrar gart-H9: lo hace la persona en cada máquina
- DDD §8 (leves R11 y R12): decidir License antes de gart-H10; gart.diff/0 se queda en /0
- gart-H2: instancias muy anidadas dan RecursionError (900 niveles); límite de profundidad con error propio o documentarlo
- gart-H2: `_ecma_pattern` solo traduce `$` (`[]x]`, `\s`, `.` difieren de ECMA-262)
- gart-H2: un NaN en la instancia pasa `minimum` si el esquema no tiene `type` (lo cierra `loads_strict` en gart-H9 o una comprobación en `validate`)
- gart-H2: un `required` repetido por `$ref` y su hermano da errores duplicados
- gart-H12 (leve): una surrogate suelta en una clave se informa con la ruta del objeto padre, no la de la clave (`tests/test_canon.py:73` lo fija); o `_pointer(path, key)` o cambiar el docstring
- gart-H12 (leve): claves subclase de `str` y `dict` con `__getitem__` redefinido no se normalizan (claves duplicadas emitidas); normalizar a `str` puro, rechazar duplicados y leer con `dict.items(value)`
- gart-H3 (leve): oi informa `additionalProperties` en la ruta del objeto (`$`, param `property`) y gart en la de la clave sobrante (`/z`, `name`); falta su fila en `gart.diff/0` o ampliar N3
- gart-H3 (leve): el caso `#nope` de `test_ref_that_does_not_resolve` (gvoice) se salta entero por H4 aunque no usa archivo hermano; portarlo aparte en `tests/copies/test_gvoice.py`
- gart-H3 revisión (leve): `_check_ref` (`gart/schema.py:159`) no ve ciclos que pasan por `allOf`/`if`/`then`/`else` (`{"if":{"type":"string"},"then":{"$ref":"#"}}` pasa `check_schema` y falla en `validate("x")`); como gvoice, y `tests/copies/test_gvoice.py:228` lo fija: arreglarlo pide fila `stricter` en `gart.diff/0`
- gart-H3 revisión (leve): `tests/copies/test_real_schemas.py:46` excusa cualquier esquema con «is not local» sin lista exacta; fijar los 7 nombres de gvoice
- gart-H3 revisión (leve): `tests/copies/test_real_schemas.py:32` indexa por `path.name`; dos esquemas homónimos en subcarpetas se pisan (usar la ruta relativa)
- gart-H3 revisión (leve): `dependentRequired` admite nombres repetidos en una lista (errores duplicados); rechazar `len(set(v)) != len(v)`
- gart-H3 revisión (leve): el error de forma de `dependentRequired` nombra `#/dependentRequired` y no la entrada mala (`#/dependentRequired/bad`)
- gart-H4 (leve): `Registry._refs` (`gart/registry.py`) toma como `$ref` una cadena bajo la clave `$ref` dentro de `const`/`enum`/`default`/`examples`, y el fingerprint o `fingerprint()` pueden fallar con «unresolved» por un dato; recorrer solo posiciones de esquema
