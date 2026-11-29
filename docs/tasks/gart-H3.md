# gart-H3: unificar las cuatro copias del validador

**Estado:** hecho (2026-11-29) · **Rama:** `claude/gart-H12` · **Plan:** DDD §7 · **Decisiones:** Q-14, Q-18, ADR 0005, ADR 0015

## Objetivo

Los tests de esquema de las cuatro copias (gimg 59, gvoice 48, gdev 35, oi 32) pasan contra `gart/schema.py`, y
cada diferencia entre copias está en `gart.diff/0` con su caso de test (inv. 8: gana la más estricta).

## Copias (solo lectura, `/home/deck/Desktop/Desarrollos/`)

| Copia | Repo | Validador | Tests |
|---|---|---|---|
| gimg | `galivelop-image-generator` | `gimg/schema.py` | `tests/test_schema.py` |
| gvoice | `galivelop-voice-generator` | `gvoice/schema.py` | `tests/test_schema.py` |
| gdev | `galivelop-developer` | `gdev/schema.py` | `tests/test_schema.py` (más `test_*_schema.py`, de sus esquemas) |
| oi | `galivelop-client-catcher` | `opportunity_intel/schema.py` | `tests/test_schema.py` |

## Pasos

1. [x] Inventario de los tests de las cuatro copias: qué palabra clave o regla prueba cada uno y en qué difiere de gart
   ([`docs/records/gart-H3-inventario.md`](../records/gart-H3-inventario.md)).
2. [x] `gart.diff/0`: esquema `gart/schemas/gart.diff.0.schema.json`, tabla `docs/records/gart.diff.json` y un test
   que la valida y comprueba que cada fila nombra un test existente.
3. [x] `allOf`, `if`/`then`/`else` (de gvoice), `maxProperties`, `dependentRequired` (de gimg) en `gart/schema.py`,
   con sus tests.
4. [x] Tests de las copias portados a `tests/copies/test_<copia>.py`, contra `gart.schema`. Lo que es de otro hito
   (`$ref` a archivo hermano y `load_schema`: H4; mensajes y `format_error`: H6; API propia de oi) se salta con
   `skipTest` que nombra la fila de `gart.diff/0` y el hito.
5. [x] Los esquemas actuales de cada copia pasan `check_schema` (inv. 8), salvo los que usan `$ref` a archivo hermano
   (H4), apuntados. Test `tests/copies/test_real_schemas.py`: lee los clones locales y se salta sin ellos (Q-21 b); la prueba
   permanente pasa al CI de cada consumidor en gart-H7/H8 (113 de 120 hoy).

## Fuera

`$ref` a archivo hermano y `load_schema` (gart-H4), catálogo es/en (gart-H6), cambiar los consumidores (gart-H7, H8).

## Comprobar

El check del proyecto; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).
