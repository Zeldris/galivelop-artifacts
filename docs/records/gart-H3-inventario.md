# gart-H3: inventario de los tests de las copias

Subagente Explore (2026-11-29), solo lectura, contra `gart/schema.py` en fed63d1. Clases: A tal cual, B con un cambio
mecánico, C palabra clave que se añade (paso 3), D de otro hito, E diferencia de comportamiento.

| Copia | Tests | A | B | C | D | E |
|---|---:|---|---|---|---|---|
| gimg | 59 | tipos (6), palabras clave (18), `false_schema` sin su `format_error`, `check_schema` (6) | — | `dependent_required` (3) | `format_error` (H6); `BrandConfig`, `ComposeConfig`, `Order*` (23, `load_schema`: H4) | E1 |
| gvoice | 48 | tipos, palabras clave, `check_schema`, `recursive_schema_over_finite_data`; partes de `malformed_containers` y `cyclic_ref` | — | `if_then_else`, `else_branch`, `all_of` y la parte `allOf` de dos más | `format_error` (H6); `$ref` a archivo hermano (6) y `load_schema` (3): H4 | E1 |
| gdev | 35 | tipos, palabras clave, `check_schema` | — | — | `format_error` (H6); `load_schema` (2): H4 | E1 |
| oi | 32 | 5 | 17: rutas `$.a[1]` → `/a/1`, `.keyword` → `.code`, `property` → `name`, sin `actual`, sin `check()`, mensajes de `SchemaError`, orden de errores | — | mensajes (2, H6), `load_schema` (H4), `Catalog`/`Operation` (2, de oi) | — |

## Diferencias (E)

| id | Qué | Copias | Más estricta |
|---|---|---|---|
| E1 | código fuera de `CODES` → error interno | gimg, gvoice, gdev lo comprueban | las copias |
| E2 | `validate` llama a `check_schema` | gart y oi sí; gimg, gvoice, gdev no | gart |
| E3 | `$ref` cíclico → `SchemaError` | gart, gvoice; gimg y gdev recursan | gart |
| E4 | `enum` lista no vacía | gart, oi; gvoice admite vacía; gimg, gdev no comprueban | gart |
| E5 | `type: []` rechazado | gart, oi; las otras tres lo admiten | gart |
| E6 | forma de `minimum`, `maximum`, longitudes y cuentas | gart, oi; las otras no (gvoice solo `required`, `enum`) | gart |
| E7 | `properties`, `$defs` no objeto → `SchemaError` | gart, gvoice; gimg y gdev dan `AttributeError` | gart |
| E8 | `$ref: "#"` (raíz) | gart lo admite; gimg y gdev exigen `#/` | gimg, gdev |
| E9 | palabras clave y anotaciones de oi | oi no tiene `const`, `$ref`, `$defs`, `minProperties`, `propertyNames` y rechaza `default`, `examples` | anotaciones: la unión (inv. 8) |
| E10 | subesquemas booleanos (`true`, `false`) | oi los rechaza; gart, gimg, gvoice, gdev los admiten y lo fijan en tests | oi |
| E11 | orden de los errores | oi en orden de recorrido (con test); gart por (ruta, código) (inv. 7) | — (inv. 7) |

## Esquemas reales

gimg 6 (`maxProperties`, `dependentRequired`), gvoice 9 (`allOf`, `if/then/else`; 6 con `$ref` a archivo hermano: H4),
gdev 21 y oi 84 sin nada fuera del subconjunto.

## Paso 5: esquemas reales contra `check_schema` (2026-11-29, gart en c62176b)

| Copia | Esquemas | Pasan | No pasan |
|---|---:|---:|---|
| gimg | 6 | 6 | — |
| gvoice | 9 | 2 | 7: `$ref` a `common.schema.json` (archivo hermano, gart-H4) |
| gdev | 21 | 21 | — |
| oi | 84 | 84 | — |

Medido en local sobre los clones (commits de `gart.diff/0`); el CI no tiene los repos.
