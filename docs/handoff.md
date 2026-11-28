<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `ccr-5bf1928c-gjj56w` (sesión en la nube; sale de `main` tras fusionar PR #1) |
| **Fase / tarea** | gart-H5 empezado: partido en 4 pasos (1. `gart/migration.py` con `MigrationError` y `Registry.add_migration`, que prueba las muestras; 2. `migrate(artifact, to, registry)` encadenado y validado en cada paso; 3. `Registry.check_migrations()` e inv. 3; 4. exportar en `gart/__init__.py` y revisión del bloque). Esperando Q-26 a Q-29 (diseño) antes del paso 1. Clones en solo lectura: `/home/user/galivelop-developer`, `/home/user/galivelop-client-catcher`, `/home/user/zeldris/galivelop-image-generator`, `/home/user/zeldris/galivelop-voice-generator`. Presupuesto de compactaciones: 1 |
| **Último punto estable** | el commit `fix(gart-H10)` de la revisión del bloque: `verify_ref` da `ref_invalid` para todo ref que `gart.common/0#/$defs/ArtifactRef` rechaza (claves extra, hash o kind mal formados; test que los compara) y `artifact_ref` exige un `KindId` válido; dos leves a pendientes |
| **Siguiente paso** | con Q-26 a Q-29 contestadas (`questions.py answer`), paso 1 de gart-H5 |
| **Check** | verde (unittest con test_copies omitido sin `GART_COPIES` y en verde con él, doctor sin FAIL, ci-local) |

## Para la próxima publicación

gart-H12 (barrido de canon.py), por pull request.

## Hecho (5 últimas)

1. 2026-11-28 — gart-H4 cerrado: D29 pasa a `alcance` (lo resuelve el `Registry`), `test_copies` acepta por `Registry` los 7 esquemas de gvoice con `$ref` a archivo hermano; el pendiente de `test_copies` de gart-H3 queda cerrado.
2. 2026-11-28 — gart-H4: `Registry` (carpetas locales, `$ref` por kind id o archivo hermano, fingerprints, owner/foreign), `namespaces.json`, `gart.common/0`; gvoice pasa de 331 fallos a 4 de texto.
3. 2026-11-28 — gart-H3 cerrado: `tools/copies_tests.py` (tests de cada copia contra gart): gdev y gimg pasan enteras, gvoice solo falla por `$ref` externos (D29, gart-H4), oi por forma (D24, D28, D31, D32); `actual` en el error type (Q-21 a)
4. 2026-11-28 — gart-H3 paso 1: tabla `gart.diff/0` (30 filas: regla, alcance, forma, pendiente), seis palabras clave de gimg y gvoice, `$ref "#"` rechazado, índices en orden numérico; `tools/copies_probe.py` para la comparación.
5. 2026-11-27 — Revisión del bloque gart-H12: `loads_strict` sin recorrido carácter a carácter (prescan de profundidad con regex, `_walk` con puntero solo al lanzar); 6 leves a pendientes.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
