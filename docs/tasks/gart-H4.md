# gart-H4: Registry (carpetas locales, `$ref` entre esquemas y fingerprints)

**Estado:** hecho (2026-11-29) · **Rama:** `claude/gart-H12` · **Plan:** DDD §7 · **Decisiones:** Q-22 c, Q-23 a, Q-24 b, Q-25 b, ADR 0016

## Objetivo

`gart.registry.Registry(folder)` carga los `*.schema.json` de una carpeta plana, los da por nombre y por `KindId`,
resuelve `$ref` a archivo hermano y comprueba los fingerprints de los estables (inv. 2). Los tests saltados por H4 en
`tests/copies/` corren.

## Pasos

1. [x] `gart/registry.py` y el resolvedor en `gart/schema.py` (`check_schema(schema, registry=None)`,
   `validate(instance, schema, registry=None)`), con `tests/test_registry.py` sobre carpetas temporales:
   - nombres `^[a-z0-9]+([.-][a-z0-9]+)*$` (admite `order`, `company.list.input`, `gart.diff.0`); uno inválido o
     desconocido es `SchemaError` que lo nombra;
   - `registry.schema(nombre | KindId)`: comprobado con `check_schema`, leído una vez, cada llamada su copia;
   - dos archivos con el mismo `KindId` es error;
   - `$ref` hermano según ADR 0016, ciclos entre archivos como `SchemaError` («cyclic»), nunca `RecursionError`;
   - `registry.fingerprint(KindId)` y `registry.fingerprints()` (el contenido de `fingerprints.json`);
     `registry.check()` (o al cargar) da error por estable sin entrada, con otra huella o entrada sobrante; cambiar un
     byte de un hermano de un estable da error (inv. 2).
2. [x] Quitar los `skipTest("gart-H4: ...")` de `tests/copies/` (gvoice 9, gdev 2, oi 1) usando un `Registry` sobre el
   clon (se salta sin clon, Q-21 b); `tests/copies/test_real_schemas.py` comprueba cada copia con su `Registry`, sin
   la marca `LATER`; portar el caso `#nope` (pendiente de gart-H3).
3. [x] `gart/__init__.py` exporta `Registry`; docstring de `gart/schema.py` al día.

## Fuera

Namespace del dueño y `gart/namespaces.json` (gart-H11), orden que escribe `fingerprints.json` (CLI, gart-H6),
migraciones (gart-H5).

## Comprobar

El check del proyecto; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).
