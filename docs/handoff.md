<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/siguiente-uy3zr4` (sale de `v/0.1.0`, que sale de `main`; PR #4 fusionado en `v/0.1.0`) |
| **Fase / tarea** | Release `v0.1.0` publicada; siguiente: gart-H7 y H8 (repos consumidores). Presupuesto de compactaciones: 2 |
| **Último punto estable** | el commit `fix(gart-H11): arreglos de la revisión de bloque` (`Findings: 5`; los 10 leves están en `docs/records/pending.md`; check verde, 524 tests). Pasos 1, 2 y 3 hechos y revisados por bloque. `release.yml` sube la tabla como artefacto y no hace push; `docs/releases/0.1.0.vendor.json` y el primer tag los pone la persona. Q-51 contestada: repos reales de gve, gmod, grun, gforge y gworld en `gart/namespaces.json` |
| **Siguiente paso** | Release `v0.1.0` publicada (PR #6 en `v/0.1.0`, tag en `2c439ea`, https://github.com/Zeldris/galivelop-artifacts/releases/tag/v0.1.0); falta llevar `docs/releases/0.1.0.vendor.json` a `v/0.1.0` con un PR. Luego gart-H7 (encargo en `docs/tasks/gart-H7.md`, sesión de gdev) y H8, de otros repos. Al cerrar la versión, PR de `v/0.1.0` a `main`. Pendiente: comprobar `tests/copies/test_gdev.py` con el clon de gdev. |
| **Check** | verde: 535 tests (41 saltados: sin clones de las copias), doctor y ci-local por pasar al commitear |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json`
2. 2026-12-01 — PR #5 fusionado en v/0.1.0: gart-H15, `_refs` solo en posiciones de esquema, sin symlinks, `fingerprint()` con `check_schema`, `sibling` privado, regla del nombre en `gart/schema.py`, test de gdev por `kinds()`
3. 2026-12-01 — PR #4 fusionado en v/0.1.0: gart-H14 (5 leves de vendor.py), retro aprobada (gart-H15 en el plan, ramas de versión en AGENTS.md y propuestas al flujo)
4. 2026-11-29 — PR #2 fusionado en `main`; gart-H11 abierto con su ficha y las preguntas Q-42 a Q-50.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
