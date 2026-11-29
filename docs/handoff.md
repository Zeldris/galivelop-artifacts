<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H11` (sale de `main` tras fusionar el PR #2) |
| **Fase / tarea** | PR #2 fusionado (gart-H12, H3, H4, H10, H5, H6); gart-H11 sin empezar |
| **Último punto estable** | `7e1a5b4`, fusión del PR #2 en `main` |
| **Siguiente paso** | gart-H11 (kit de copia, `gart/namespaces.json`): preguntas, ficha y `/clear` antes de implementar |
| **Check** | verde: 449 tests (2 saltados: los de oi que no son de gart), doctor sin FAIL, ci-local válido |

## Para la próxima publicación

gart-H11 y gart-H13 (y lo que siga en esta rama), por pull request.

## Hecho (5 últimas)

1. 2026-11-29 — PR #2 fusionado en `main` (`7e1a5b4`) con el CI en verde y la confirmación de la persona.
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
