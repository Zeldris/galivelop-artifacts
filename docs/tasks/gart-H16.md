# gart-H16: barrido de `gart/canon.py`

**Estado:** cerrada · **Rama:** `claude/gart-H16` → PR a `v/0.2.0` · **Plan:** DDD §7 (fila gart-H16) · **Abierto:** 2026-12-03

## Objetivo

Cerrar los 3 leves de `gart/canon.py` que siguen en `docs/records/pending.md`.

## Leves y decisión

Sin preguntas: se toma la recomendación que da cada leve en `pending.md`.

1. **Surrogate suelta en una clave (gart-H12):** la ruta sigue siendo la del objeto padre y se corrige el docstring.
   Porqué: el puntero a la clave contendría la propia surrogate y no se podría imprimir ni codificar.
2. **Claves subclase de `str` y `dict` con `__getitem__` redefinido (gart-H12):** al emitir, el objeto se lee con
   `dict.items(value)`, las claves se pasan a `str` puro y dos claves que queden iguales se rechazan. Porqué: hoy salen
   claves duplicadas en el canon.
3. **Entero de más de 4300 cifras (gart-H6):** `_check_int` da `CanonError` `canon.int_range` y describe el valor sin
   pasarlo entero a `str`. Porqué: hoy sale un `ValueError` normal.

## Hecho / falta

- [x] 1 · [x] 2 · [x] 3
- [x] Quitar los 3 de `pending.md`.
- [x] Revisión del diff: 4 leves; arreglados los 2 que tocaba el diff (clave duplicada con surrogate y las frases de la inv. 9), los otros 2 en `pending.md`.
- [x] PR #12 a `v/0.2.0` abierto.
- [x] Fusión del PR #12 en `v/0.2.0` (`a9baaf4`).
