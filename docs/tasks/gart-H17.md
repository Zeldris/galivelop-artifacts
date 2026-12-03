# gart-H17: barrido de `gart/cli.py`

**Estado:** en curso · **Rama:** `claude/gart-H17` → PR a `v/0.2.0` · **Plan:** DDD §7 (fila gart-H17) · **Abierto:** 2026-12-03

## Objetivo

Cerrar los 3 leves de `gart/cli.py` (revisión de gart-H6) que siguen en `docs/records/pending.md`.

## Leves y decisión

Sin preguntas: se toma la recomendación que da cada leve en `pending.md`.

1. **`fingerprints --check` con un esquema inválido o un kind duplicado:** se cargan y comprueban los esquemas antes de
   `registry.check()`, de modo que un esquema inválido o un kind duplicado salga con 2 (como `show`, `validate` y
   `--write`) y el 1 quede solo para fingerprints que no casan. Porqué: hoy el 1 no distingue «el archivo no está al día»
   de «la carpeta está rota».
2. **`--schemas ""` tomado como ausente:** se compara con `is None`, y un `--schemas` vacío se rechaza con salida 2.
   Porqué: `fingerprints --write --schemas "$UNSET"` reescribiría el `fingerprints.json` del paquete, y con `is None`
   a secas una ruta vacía sería la carpeta actual.
3. **`sys.exit()` al importar un módulo de `--migrations`:** se captura también `SystemExit` como `cli.migrations_import`
   con salida 2. Porqué: hoy el proceso termina sin mensaje.

## Hecho / falta

- [x] 1 · [x] 2 · [x] 3 (un test rojo sin su arreglo por leve)
- [x] Quitar los 3 de `pending.md`.
- [x] Revisión del diff (en la sesión, diff pequeño): sin hallazgos graves ni medios; partida una línea de más de 120 columnas.
- [x] PR #13 a `v/0.2.0` abierto.
- [ ] Fusión del PR #13 en `v/0.2.0` (CI en verde y confirmación de la persona).
