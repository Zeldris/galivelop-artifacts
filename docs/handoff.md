<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H12` (sale de `main` tras fusionar el PR #1) |
| **Fase / tarea** | gart-H6 (catálogo es/en y CLI): ficha con Q-32 a Q-36 a; paso 1 (catálogo) hecho, falta el paso 2 (CLI). Presupuesto de compactaciones: 1 |
| **Último punto estable** | el commit `feat(gart-H6): catálogo es/en y format_error` |
| **Siguiente paso** | paso 2 de `docs/tasks/gart-H6.md` (la CLI: `tests/test_cli.py` en rojo, `gart/cli.py`, `gart/__main__.py`), luego paso 3 |
| **Check** | verde: 410 tests (2 saltados: los de oi que no son de gart), doctor sin FAIL, ci-local válido |

## Para la próxima publicación

gart-H12 y gart-H3 (y lo que siga en esta rama), por pull request.

## Hecho (5 últimas)

1. 2026-11-29 — Revisión del bloque gart-H10: 1 medio arreglado (verify_ref solo captura CanonError), 4 leves arreglados, 1 a pendientes.
2. 2026-11-29 — gart-H10: `gart.common/0` (`ContentHash`, `ArtifactRef`, `License`, `Timestamp`, `Meta`) y `verify_ref`/`artifact_ref` (códigos `ref.*`).
3. 2026-11-29 — gart-H4: `Registry` (nombres y KindId, `$ref` a hermanos, fingerprints del cierre) y revisión del bloque (1 medio arreglado, 5 leves).
4. 2026-11-29 — gart-H3: copias unificadas (`gart.diff/0`, cuatro palabras clave, 174 tests portados) y revisión del bloque (1 medio arreglado, 5 leves).
5. 2026-11-29 — Revisión del bloque gart-H12: 3 arreglos en `gart/canon.py` (profundidad independiente de la pila, mensaje único), 2 leves apuntados.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
