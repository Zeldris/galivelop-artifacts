<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gart-H17`, desde `claude/gart-H16` (`174b459`, contiene `v/0.2.0` en `a9baaf4`) |
| **Fase / tarea** | gart-H17 en curso: barrido de `gart/cli.py` ([ficha](tasks/gart-H17.md)) |
| **Último punto estable** | `claude/gart-H17`: los 3 leves de `gart/cli.py` cerrados; check verde: 564 tests (3 saltados) |
| **Siguiente paso** | **WIP:** `v/0.2.0` fusionada aquí (`d56edfa`); con los clones fallan 4 tests de `tests/copies/` por cambios de gdev (`gdev.event/1`) y gvoice (`exclusiveMinimum`), ajenos a la fusión (pendientes). La persona decide: subir con el check sin copias y tarea aparte (recomendado), arreglarlo en esta rama o esperar. Luego fusionar el PR #13 y el PR #15 (flujo fijo y gvsd) en `v/0.2.0`. |
| **Check** | rojo con los clones: 4 fallos en `tests/copies/` (gdev y gvoice); verde sin ellos |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-08 — Tag v0.1.0 movido a 871ba2f (main) el 2026-12-03 desde local con confirmación de la persona; ls-remote da refs/tags/v0.1.0^{} = 871ba2f, la release sigue en el tag y release.yml corrió en verde (run 47163702157). Flujo actualizado a v0.10.2 (/gw-update, e726f18).
2. 2026-12-03 — gart-H16: PR #12 fusionado en `v/0.2.0` (barrido de `gart/canon.py`, 3 leves y 2 hallazgos de la revisión)
3. 2026-12-03 — gart-H13: PR #11 fusionado en `v/0.2.0` (barrido de `gart/schema.py`, 7 leves y 7 hallazgos de la revisión; `__version__` 0.2.0)
4. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json` (PR #7 la lleva a v/0.1.0; notas con enlace absoluto a la tabla)
5. 2026-12-01 — PR #5 fusionado en v/0.1.0: gart-H15, `_refs` solo en posiciones de esquema, sin symlinks, `fingerprint()` con `check_schema`, `sibling` privado, regla del nombre en `gart/schema.py`, test de gdev por `kinds()`

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
