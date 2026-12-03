<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H13` (sale de `v/0.2.0`, abierta el 2026-12-03 desde `main` `871ba2f`; PR a `v/0.2.0`) |
| **Fase / tarea** | gart-H13, barrido de `gart/schema.py` (ficha `docs/tasks/gart-H13.md`), primer trabajo de `v/0.2.0`. Presupuesto de compactaciones: 2 |
| **Último punto estable** | gart-H13: 7 leves (`c893a13`), `__version__` 0.2.0 (`3b6527a`) y los 7 hallazgos de la revisión arreglados (`c5fc4a4`). Check verde: 555 tests (3 saltados); `tests/copies/` corrió con los clones de la Deck el 2026-12-03 (solo saltan 2 de oi, por diseño) |
| **Siguiente paso** | PR de `claude/gart-H13` a `v/0.2.0` con CI en verde; se fusiona con confirmación de la persona. gart-H7 en la sesión de gdev. Después: barridos de canon, cli, gart_api y vendor con los leves de `pending.md`. |
| **Check** | verde: 555 tests (3 saltados), doctor y ci-local |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json` (PR #7 la lleva a v/0.1.0; notas con enlace absoluto a la tabla)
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
