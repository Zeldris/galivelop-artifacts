<!-- galivelop-workflow v0.10.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `ccr-5bf1928c-gjj56w` (sesión en la nube; sale de `main` tras fusionar PR #1) |
| **Fase / tarea** | gart-H5 pasos 1 a 3 hechos (`gart/migration.py`, `Registry.add_migration`/`migration`/`check_migrations`, `tests/test_migration.py`) y revisión del bloque aplicada: 2 medios arreglados (`schema` duplicado en `step`; `check_migrations(owner)` solo mira los kinds del dueño), 1 medio rechazado (`check_migrations` sigue avisando de un /n que falta porque el dueño tiene que publicarlo), 3 leves a pendientes. Clones en solo lectura: `/home/user/galivelop-developer`, `/home/user/galivelop-client-catcher`, `/home/user/zeldris/galivelop-image-generator`, `/home/user/zeldris/galivelop-voice-generator`. Presupuesto de compactaciones: 1 |
| **Último punto estable** | el commit `chore(flujo)` que actualiza Galivelop-workflow a v0.10.0 (check en verde en local), sobre el `fix(gart-H5)` |
| **Siguiente paso** | cerrar gart-H5: mirar el CI y pasar a gart-H6, catálogo es/en y CLI (nivel «varios pasos») |
| **Check** | verde (unittest con test_copies omitido sin `GART_COPIES` y en verde con él, doctor sin FAIL, ci-local) |

## Para la próxima publicación

gart-H12 (barrido de canon.py), por pull request.

## Hecho (5 últimas)

1. 2026-11-29 — Flujo Galivelop-workflow 0.9.1 → v0.10.0 (`/gw-update`): 110 archivos del flujo al día, AGENTS.md y CLAUDE.md con la plantilla nueva (reglas del proyecto intactas), marcas v0.10.0 en REVIEW, GLOSSARY, bitácora y gw-opt-tokens; doctor sin FAIL.
2. 2026-11-28 — gart-H4 cerrado: D29 pasa a `alcance` (lo resuelve el `Registry`), `test_copies` acepta por `Registry` los 7 esquemas de gvoice con `$ref` a archivo hermano; el pendiente de `test_copies` de gart-H3 queda cerrado.
3. 2026-11-28 — gart-H4: `Registry` (carpetas locales, `$ref` por kind id o archivo hermano, fingerprints, owner/foreign), `namespaces.json`, `gart.common/0`; gvoice pasa de 331 fallos a 4 de texto.
4. 2026-11-28 — gart-H3 cerrado: `tools/copies_tests.py` (tests de cada copia contra gart): gdev y gimg pasan enteras, gvoice solo falla por `$ref` externos (D29, gart-H4), oi por forma (D24, D28, D31, D32); `actual` en el error type (Q-21 a)
5. 2026-11-28 — gart-H3 paso 1: tabla `gart.diff/0` (30 filas: regla, alcance, forma, pendiente), seis palabras clave de gimg y gvoice, `$ref "#"` rechazado, índices en orden numérico; `tools/copies_probe.py` para la comparación.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
