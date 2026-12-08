<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/flujo-gvsd` (sale de `v/0.2.0` `4e30d80`; PR a `v/0.2.0`) |
| **Fase / tarea** | Flujo fijo rama de trabajo → PR → `v/<x.y.z>` → PR → `main` (regla en AGENTS.md, traída de `claude/siguiente-uy3zr4`); `releaseCheckBranches: ["v/*"]`; gvsd activado (`gvsd.enabled`, skills `gvsd-send` y `gvsd-inbox`). Presupuesto de compactaciones: 0 |
| **Último punto estable** | este commit; check verde salvo `tests/copies/` (ver pendientes: gdev y gvoice cambiaron) |
| **Siguiente paso** | PR de `claude/flujo-gvsd` a `v/0.2.0` y fusionarlo con CI verde y confirmación; luego el PR #13 (gart-H17). |
| **Check** | verde sin `tests/copies/`; con los clones, 4 fallos ajenos a esta rama (pendientes) |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-08 — Tag v0.1.0 movido a 871ba2f (main) el 2026-12-03 desde local con confirmación de la persona; ls-remote da refs/tags/v0.1.0^{} = 871ba2f, la release sigue en el tag y release.yml corrió en verde (run 47163702157). Flujo actualizado a v0.10.2 (/gw-update, e726f18).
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
