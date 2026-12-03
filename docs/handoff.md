<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H16` (sale de `v/0.2.0` `c27ed41`, con la bitácora de `claude/gart-H13`; PR a `v/0.2.0`) |
| **Fase / tarea** | gart-H16: 3 leves cerrados y diff revisado ([ficha](tasks/gart-H16.md)); PR #12 a `v/0.2.0` abierto, falta fusionarlo. Presupuesto de compactaciones: 1 |
| **Último punto estable** | los arreglos de la revisión de gart-H16 (`d40a47c`), CI verde, en `claude/gart-H16`; check verde: 561 tests (3 saltados) |
| **Siguiente paso** | Con el CI del PR #12 en verde y confirmación de la persona, fusionarlo en `v/0.2.0`; después barridos de cli, gart_api y vendor. gart-H7 en la sesión de gdev. |
| **Check** | verde: 561 tests (3 saltados), doctor y ci-local |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-03 — gart-H13: PR #11 fusionado en `v/0.2.0` (barrido de `gart/schema.py`, 7 leves y 7 hallazgos de la revisión; `__version__` 0.2.0)
2. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json` (PR #7 la lleva a v/0.1.0; notas con enlace absoluto a la tabla)
3. 2026-12-01 — PR #5 fusionado en v/0.1.0: gart-H15, `_refs` solo en posiciones de esquema, sin symlinks, `fingerprint()` con `check_schema`, `sibling` privado, regla del nombre en `gart/schema.py`, test de gdev por `kinds()`
4. 2026-12-01 — PR #4 fusionado en v/0.1.0: gart-H14 (5 leves de vendor.py), retro aprobada (gart-H15 en el plan, ramas de versión en AGENTS.md y propuestas al flujo)
5. 2026-11-29 — PR #2 fusionado en `main`; gart-H11 abierto con su ficha y las preguntas Q-42 a Q-50.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
