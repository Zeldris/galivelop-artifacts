<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H12` (sale de `main` tras fusionar el PR #1) |
| **Fase / tarea** | gart-H3 en curso ([`docs/tasks/gart-H3.md`](tasks/gart-H3.md)): Q-18 a, el §6 admite `allOf`, `if/then/else`, `maxProperties` y `dependentRequired` (ADR 0015). Paso 1 hecho ([`docs/records/gart-H3-inventario.md`](records/gart-H3-inventario.md)); paso 3 hecho (28a72c3); paso 2 hecho (fd108dd: `gart.diff/0`, 16 filas, guarda E1); paso 4 hecho (1b941c4: 174 tests en `tests/copies/`, 42 saltados por hito, 0 fallos esperados); paso 5 hecho (Q-21 b: 113 de 120 esquemas reales pasan, los 7 de gvoice esperan a H4); revisión del bloque hecha (1 medio en arreglo por un subagente: 25 tests de gimg saltados sin motivo; 5 leves a pendientes); Q-19 b y Q-20 b: `$ref "#"` y subesquemas booleanos se admiten como excepciones en `gart.diff/0`. gart-H12 hecho y revisado. Presupuesto de compactaciones: 1 |
| **Último punto estable** | el commit `fix(gart-H12): _emit iterativo y profundidad medida antes de parsear` |
| **Siguiente paso** | revisar el commit del arreglo (`Findings: 1`), subirlo y cerrar gart-H3 |
| **Check** | verde: 307 tests (42 saltados; 4 más sin los clones), doctor sin FAIL, ci-local válido |

## Para la próxima publicación

gart-H12 (y lo que siga en esta rama), por pull request.

## Hecho (5 últimas)

1. 2026-11-29 — Revisión del bloque gart-H12: 3 arreglos en `gart/canon.py` (profundidad independiente de la pila, mensaje único), 2 leves apuntados.
2. 2026-11-29 — gart-H12: barrido de `gart/canon.py` (5 leves de gart-H9 cerrados, 3 tests nuevos y vectores).
3. 2026-11-27 — Fase 1 hacia `main` (diff desde 3326968): sin graves ni medios, 2 leves a pendientes; docs de la inv. 9 y ADR 0007 al día (floats ≥ 2^53).
4. 2026-11-27 — Revisión del bloque gart-H9: entero enorme y sustitutos sueltos rechazados por `loads_strict` como CanonError, motivos de test no vacíos; 4 leves apuntados.
5. 2026-11-27 — gart-H9: `gart/canon.py` (`CanonError`, `loads_strict`, `canonical_bytes` JCS, `content_hash`, `file_hash`), vectores en `tests/vectors/canon.json` y 16 tests.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
