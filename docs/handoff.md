<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `v/0.2.0` (versión en curso). Flujo fijo: rama de trabajo `claude/<tema>` → PR → `v/0.2.0` → PR → `main` |
| **Fase / tarea** | PR #15 (flujo fijo, `releaseCheckBranches: ["v/*"]`, gvsd activado) y PR #13 (gart-H17, barrido de `gart/cli.py`) fusionados en `v/0.2.0` con confirmación de la persona (2026-12-08) |
| **Último punto estable** | fusión del PR #13 en `v/0.2.0`; CI verde en los dos PR |
| **Siguiente paso** | **`claude/siguiente-uy3zr4` (esta sesión): lo público de GitHub en inglés** (Q-56..Q-60): hecho README.md y CHANGELOG en inglés, LICENSE MIT, `languages.public` en (`99536a4`). La sesión no puede editar releases ni topics (403 del proxy): **la persona** pega en GitHub las notas de v0.1.0 en inglés (texto en el CHANGELOG, sección 0.1.0) y pone los topics python, json, json-schema, validation, schema-migration, stdlib. Falta el PR a `v/0.2.0` (con confirmación). **Otra sesión:** gart-H19 (P-d0qbrn, aceptada en forma reducida, Q-55): `gvsd` registrado en `gart/namespaces.json` en la rama `claude/gvsd-namespace`; falta PR a `v/0.2.0` con CI verde y confirmación de la persona, y luego `gvsd deliver P-d0qbrn --commit <sha>` con el commit subido. Respuesta ya dada en el Hilo. Luego gart-H18 (`tests/copies/` con gdev y gvoice, [ficha](tasks/gart-H18.md)), barridos de gart_api y vendor. gart-H7 en la sesión de gdev. |
| **Check** | verde sin `tests/copies/` (como el CI; decisión de la persona del 2026-12-08); con los clones, 4 fallos que van a gart-H18 |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-08 — PR #15 (flujo fijo por rama de versión, gvsd activado) y PR #13 (gart-H17) fusionados en `v/0.2.0`; `main` fusionada antes en `v/0.2.0` (`4e30d80`)
2. 2026-12-08 — Tag v0.1.0 movido a 871ba2f (main) el 2026-12-03 desde local con confirmación de la persona; ls-remote da refs/tags/v0.1.0^{} = 871ba2f, la release sigue en el tag y release.yml corrió en verde (run 47163702157). Flujo actualizado a v0.10.2 (/gw-update, e726f18).
3. 2026-12-03 — gart-H16: PR #12 fusionado en `v/0.2.0` (barrido de `gart/canon.py`, 3 leves y 2 hallazgos de la revisión)
4. 2026-12-03 — gart-H13: PR #11 fusionado en `v/0.2.0` (barrido de `gart/schema.py`, 7 leves y 7 hallazgos de la revisión; `__version__` 0.2.0)
5. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json` (PR #7 la lleva a v/0.1.0; notas con enlace absoluto a la tabla)

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
