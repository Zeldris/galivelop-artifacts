<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H12` (sale de `main` tras fusionar el PR #1) |
| **Fase / tarea** | gart-H4 hecho ([`docs/tasks/gart-H4.md`](tasks/gart-H4.md)): `gart/registry.py`, `$ref` a hermanos, fingerprints del cierre (ADR 0016); los tests de las copias de H4 corren (7 saltados de 338: H6 y API de oi); 120 esquemas reales pasan el `Registry`. Revisión del bloque cerrada (`Findings: 1`; 5 leves a pendientes). Presupuesto de compactaciones: 1 |
| **Último punto estable** | el commit `fix(gart-H4): un esquema ilegible no rompe la búsqueda por KindId` |
| **Siguiente paso** | gart-H10 (`ArtifactRef`, `gart.common/0` y `License`): Q-17 a; esperando Q-26 (cómo se apunta a `gart.common/0`) y Q-27 (forma de `License` y `ArtifactRef`) antes de escribir código |
| **Check** | verde: 338 tests (7 saltados con los clones), doctor sin FAIL, ci-local válido |

## Para la próxima publicación

gart-H12 y gart-H3 (y lo que siga en esta rama), por pull request.

## Hecho (5 últimas)

1. 2026-11-29 — gart-H4: `Registry` (nombres y KindId, `$ref` a hermanos, fingerprints del cierre) y revisión del bloque (1 medio arreglado, 5 leves).
2. 2026-11-29 — gart-H3: copias unificadas (`gart.diff/0`, cuatro palabras clave, 174 tests portados) y revisión del bloque (1 medio arreglado, 5 leves).
3. 2026-11-29 — Revisión del bloque gart-H12: 3 arreglos en `gart/canon.py` (profundidad independiente de la pila, mensaje único), 2 leves apuntados.
4. 2026-11-29 — gart-H12: barrido de `gart/canon.py` (5 leves de gart-H9 cerrados, 3 tests nuevos y vectores).
5. 2026-11-27 — Fase 1 hacia `main` (diff desde 3326968): sin graves ni medios, 2 leves a pendientes; docs de la inv. 9 y ADR 0007 al día (floats ≥ 2^53).

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
