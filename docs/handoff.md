<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H16`, cerrada; la siguiente tarea sale de `v/0.2.0` (`a9baaf4`) en su propia rama, con la bitácora de `claude/gart-H16` |
| **Fase / tarea** | gart-H16 cerrada: PR #12 fusionado en `v/0.2.0` ([ficha](tasks/gart-H16.md)). Ninguna tarea en curso |
| **Último punto estable** | `v/0.2.0` en `a9baaf4`; check verde: 561 tests (3 saltados) |
| **Siguiente paso** | Abrir el barrido de `gart/cli.py` (sus leves en `pending.md`) en una rama nueva desde `v/0.2.0`; después gart_api y vendor. gart-H7 en la sesión de gdev. |
| **Check** | verde: 561 tests (3 saltados), doctor y ci-local |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-03 — gart-H16: PR #12 fusionado en `v/0.2.0` (barrido de `gart/canon.py`, 3 leves y 2 hallazgos de la revisión)
2. 2026-12-03 — gart-H13: PR #11 fusionado en `v/0.2.0` (barrido de `gart/schema.py`, 7 leves y 7 hallazgos de la revisión; `__version__` 0.2.0)
3. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json` (PR #7 la lleva a v/0.1.0; notas con enlace absoluto a la tabla)
4. 2026-12-01 — PR #5 fusionado en v/0.1.0: gart-H15, `_refs` solo en posiciones de esquema, sin symlinks, `fingerprint()` con `check_schema`, `sibling` privado, regla del nombre en `gart/schema.py`, test de gdev por `kinds()`
5. 2026-12-01 — PR #4 fusionado en v/0.1.0: gart-H14 (5 leves de vendor.py), retro aprobada (gart-H15 en el plan, ramas de versión en AGENTS.md y propuestas al flujo)

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
