# gart-H13: barrido de `gart/schema.py`

**Estado:** cerrado (PR #11 en `v/0.2.0`) · **Rama:** `claude/gart-H13` → PR a `v/0.2.0` · **Plan:** DDD §7 (fila gart-H13) · **Abierto:** 2026-12-03

## Objetivo

Cerrar los 7 leves de `gart/schema.py` que siguen en `docs/records/pending.md` (de gart-H2 y de la revisión de
gart-H3), con un test que falla sin su arreglo por cada leve. Primer trabajo de `v/0.2.0`; la persona eligió el 2026-12-03
abrir la versión ya, en paralelo a gart-H7 en la sesión de gdev, y repartir el barrido a un subagente `gw-worker`.

## Leves y decisión

Sin preguntas: se toma la recomendación que da cada leve en `pending.md`.

1. **Anidación (gart-H2):** una instancia con más de `canon.MAX_DEPTH` (256) niveles da un error propio
   (`schema.depth`, params `limit`, textos es/en) en vez de `RecursionError`. Porqué: el mismo límite que el canon, en
   todos los intérpretes.
2. **`_ecma_pattern` (gart-H2):** traduce además `.` (fuera de clase: `[^\n\r  ]`), `\s`/`\S` (blancos de
   ECMA-262), `[]` (`(?!)`) y `[^]` (`[\s\S]`). Porqué: `pattern` es ECMA-262 por norma.
3. **NaN o infinito en la instancia (gart-H2):** `validate` los rechaza aunque el esquema no tenga `type`. Porqué: una
   instancia no canónica no pasa ninguna palabra numérica.
4. **`required` repetido por `$ref` y hermano (gart-H2):** sin errores duplicados (mismo path, código y params).
5. **Ciclos de `$ref` por `allOf`/`if`/`then`/`else` (gart-H3):** `check_schema` los rechaza. Más estricto que la
   copia de gvoice: fila `stricter` en `docs/records/gart.diff.json` y el test de `tests/copies/test_gvoice.py` que lo fija, al día.
6. **`dependentRequired` con nombres repetidos (gart-H3):** `check_schema` lo rechaza.
7. **Ruta del error de forma de `dependentRequired` (gart-H3):** nombra la entrada mala (`#/dependentRequired/<clave>`).

## Hecho / falta

- [x] 1 · [x] 2 · [x] 3 · [x] 4 · [x] 5 · [x] 6 · [x] 7
- [x] Quitar los 7 de `pending.md`.
- [x] Revisión del diff (fase 1): 7 hallazgos arreglados en `c5fc4a4`.
- [x] PR #11 a `v/0.2.0`, fusionado.
