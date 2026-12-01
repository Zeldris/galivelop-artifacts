<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/siguiente-uy3zr4` (sale de `v/0.1.0`, que sale de `main`; PR #4 fusionado en `v/0.1.0`) |
| **Fase / tarea** | gart-H11 (kit de copia y namespaces): ficha `docs/tasks/gart-H11.md` con Q-42 a Q-50 contestadas (todas «a»), forma y tres pasos. Presupuesto de compactaciones: 2 |
| **Último punto estable** | el commit `fix(gart-H11): arreglos de la revisión de bloque` (`Findings: 5`; los 10 leves están en `docs/records/pending.md`; check verde, 524 tests). Pasos 1, 2 y 3 hechos y revisados por bloque. `release.yml` sube la tabla como artefacto y no hace push; `docs/releases/0.1.0.vendor.json` y el primer tag los pone la persona. Pendiente de la persona: los repos de gve, gmod, grun, gforge y gworld en `gart/namespaces.json` (Q-51) |
| **Siguiente paso** | gart-H11 fusionada (PR #3). Pendiente de la persona: Q-51, el tag `v0.1.0` y `docs/releases/0.1.0.vendor.json`. gart-H14 hecha y revisada en sesión (5 leves de `gart/vendor.py` arreglados, un test rojo por leve; sin hallazgos nuevos). Flujo nuevo: rama por tarea → PR a `v/0.1.0` → PR a `main` (regla en `AGENTS.md`). Retro aprobada y aplicada (gart-H15 en el plan, `AGENTS.md`); PR #4 (gart-H14) fusionado en `v/0.1.0`; la marca de revisión de esta versión está en `a674f96`. Queda: gart-H15 (barrido de `registry.py`) en su rama de tarea hacia `v/0.1.0`, Q-51, el tag `v0.1.0` y, al cerrar la versión, el PR de `v/0.1.0` a `main`. Después: lo que queda del plan (gart-H7 y gart-H8) toca los repos consumidores (gdev, gimg, gvoice, oi, gve), que desde aquí no se modifican: la persona decide si abrir sesión en ellos o ir ya a `main` (fases 2 y 3: retro y marca de revisión) |
| **Check** | verde: 449 tests (2 saltados: los de oi que no son de gart), doctor sin FAIL, ci-local válido |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-11-29 — PR #2 fusionado en `main`; gart-H11 abierto con su ficha y las preguntas Q-42 a Q-50.
2. 2026-11-29 — Fase 2 del PR: retro y gasto (`docs/records/retro-2026-11-29-h12-h3-h4-h10-h5-h6.md`), Q-37 a Q-41 sí: reglas en `AGENTS.md`, gart-H13 en el plan.
3. 2026-11-29 — Revisión del bloque gart-H6: 3 medios arreglados (kind_id.format sin pattern, hash --bytes de binarios, fingerprints --write sin permiso), 5 leves y 1 a decidir a pendientes.
4. 2026-11-29 — gart-H6: catálogo es/en (`gart/i18n.py`, `format_error`) y CLI `python3 -m gart` (validate, migrate, list, show, hash, ref, fingerprints).
5. 2026-11-29 — Revisión del bloque gart-H10: 1 medio arreglado (verify_ref solo captura CanonError), 4 leves arreglados, 1 a pendientes.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
