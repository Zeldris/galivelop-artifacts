<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/siguiente-uy3zr4` (sale de `main` tras fusionar el PR #2) |
| **Fase / tarea** | gart-H11 (kit de copia y namespaces): ficha `docs/tasks/gart-H11.md` con Q-42 a Q-50 contestadas (todas «a»), forma y tres pasos. Presupuesto de compactaciones: 2 |
| **Último punto estable** | el commit `feat(gart-H11): gart vendor, vendor --check y vendor_check` (pasos 1 y 2 hechos; check verde, 489 tests; `--foreign` copia a `<destino>/<source>/`; el bloque ya pasa de `changeSize.block` líneas: revisión de bloque con `Findings:` antes de `main`; `red-without-fix.sh` sobre `gart/vendor.py` se hará cuando esté subido, comprobado a mano). Pendiente de la persona: los repos de gve, gmod, grun, gforge y gworld en `gart/namespaces.json` son una suposición (pregunta abierta en `docs/questions.md`) |
| **Siguiente paso** | paso 3 de gart-H11 (`gart/templates/test_vendor.py`, `gart vendor --test`, test sobre copia temporal, `CHANGELOG.md` y CI en tags `v*`) |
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
