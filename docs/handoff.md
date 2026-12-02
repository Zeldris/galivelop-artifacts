<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/siguiente-uy3zr4` (sale de `v/0.1.0`, que sale de `main`; PR #4 fusionado en `v/0.1.0`) |
| **Fase / tarea** | gart-H15 cerrado: PR #5 fusionado en `v/0.1.0` (CI verde). Siguiente: gart-H7 y H8 (repos consumidores). Presupuesto de compactaciones: 2 |
| **Último punto estable** | el commit `fix(gart-H11): arreglos de la revisión de bloque` (`Findings: 5`; los 10 leves están en `docs/records/pending.md`; check verde, 524 tests). Pasos 1, 2 y 3 hechos y revisados por bloque. `release.yml` sube la tabla como artefacto y no hace push; `docs/releases/0.1.0.vendor.json` y el primer tag los pone la persona. Q-51 contestada: repos reales de gve, gmod, grun, gforge y gworld en `gart/namespaces.json` |
| **Siguiente paso** | Release `v0.1.0` (Q-52 a Q-54: a, a, a): CHANGELOG fechado; PR de esta rama a `v/0.1.0`, tag `v0.1.0` en su punta, release de GitHub con la sección del CHANGELOG, y `docs/releases/0.1.0.vendor.json` del artefacto de `release.yml`. Luego gart-H7 (encargo en `docs/tasks/gart-H7.md`, se hace en una sesión de gdev) y H8, que también son de otros repos. De la persona: el tag `v0.1.0` y `docs/releases/0.1.0.vendor.json`. Al cerrar la versión, PR de `v/0.1.0` a `main`. Pendiente: comprobar `tests/copies/test_gdev.py` con el clon de gdev. |
| **Check** | verde: 535 tests (41 saltados: sin clones de las copias), doctor y ci-local por pasar al commitear |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-01 — PR #5 fusionado en v/0.1.0: gart-H15, `_refs` solo en posiciones de esquema, sin symlinks, `fingerprint()` con `check_schema`, `sibling` privado, regla del nombre en `gart/schema.py`, test de gdev por `kinds()`
2. 2026-12-01 — PR #4 fusionado en v/0.1.0: gart-H14 (5 leves de vendor.py), retro aprobada (gart-H15 en el plan, ramas de versión en AGENTS.md y propuestas al flujo)
3. 2026-11-29 — PR #2 fusionado en `main`; gart-H11 abierto con su ficha y las preguntas Q-42 a Q-50.
4. 2026-11-29 — Fase 2 del PR: retro y gasto (`docs/records/retro-2026-11-29-h12-h3-h4-h10-h5-h6.md`), Q-37 a Q-41 sí: reglas en `AGENTS.md`, gart-H13 en el plan.
5. 2026-11-29 — Revisión del bloque gart-H6: 3 medios arreglados (kind_id.format sin pattern, hash --bytes de binarios, fingerprints --write sin permiso), 5 leves y 1 a decidir a pendientes.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
