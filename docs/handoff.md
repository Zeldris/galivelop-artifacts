<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/siguiente-uy3zr4` (sale de `v/0.1.0`, que sale de `main`; PR #4 fusionado en `v/0.1.0`) |
| **Fase / tarea** | `v/0.1.0` fusionada en `main` (PR #9, `871ba2f`, CI verde, retro aprobada, marca de revisión en `199330f`). Siguiente: gart-H7 y H8 (repos consumidores). Presupuesto de compactaciones: 2 | **Actualización del flujo a v0.10.2 en curso (`/gw-update`, WIP):** aplicada, falta quitar el gancho duplicado de `settings.json` y el PR.
| **Último punto estable** | `871ba2f`, fusión del PR #9 en `main`; los leves están en `docs/records/pending.md` (incluidos 1 leve y 1 aviso de la revisión final). Check verde: 535 tests (40 saltados: sin clones de las copias) |
| **Siguiente paso** | **Terminar `/gw-update` (0.10.2):** borrar la entrada 0 del `PreToolUse` de `.claude/settings.json` (duplica la `^mcp__.*github.*__|^Bash$`; `doctor.py` da FAIL hasta entonces; el modo automático la denegó: la autoriza o la borra la persona), pasar el check y abrir el PR a `main` tras las tres fases. **Después:** **Agente en local (no en la nube: el proxy de la sesión en la nube corta el push forzado de tags):** mover el tag `v0.1.0` (hoy en `2c439ea`, sin `docs/releases/0.1.0.vendor.json`) a `871ba2f` (`main`): `git tag -a -f v0.1.0 871ba2f -m "gart 0.1.0"` y `git push --force origin refs/tags/v0.1.0`; `gart/` es idéntico en ambos commits. Comprobar con `git ls-remote --tags origin` y que la release de GitHub apunta al tag nuevo; apuntar aquí el resultado. De la persona: correr `tests/copies/` con los clones. gart-H7 (encargo en `docs/tasks/gart-H7.md`, sesión de gdev) y H8, de otros repos. Al abrir `v/0.2.0`, barridos de los leves por módulo (C1 de la retro). Si se borra `v/0.1.0`, cambiar a `main` el enlace de las notas de la release. |
| **Check** | verde: 535 tests (41 saltados: sin clones de las copias), doctor y ci-local por pasar al commitear |

## Para la próxima publicación

gart-H11 (y lo que siga en esta rama), por pull request. El PR #2 (gart-H12 a gart-H6) ya está en `main`.

## Hecho (5 últimas)

1. 2026-12-02 — Release `v0.1.0`: PR #6 fusionado en v/0.1.0 (namespaces reales, CHANGELOG fechado), tag, CI de `release.yml` verde, release de GitHub con la sección del CHANGELOG y la tabla `docs/releases/0.1.0.vendor.json` (PR #7 la lleva a v/0.1.0; notas con enlace absoluto a la tabla)
2. 2026-12-01 — PR #5 fusionado en v/0.1.0: gart-H15, `_refs` solo en posiciones de esquema, sin symlinks, `fingerprint()` con `check_schema`, `sibling` privado, regla del nombre en `gart/schema.py`, test de gdev por `kinds()`
3. 2026-12-01 — PR #4 fusionado en v/0.1.0: gart-H14 (5 leves de vendor.py), retro aprobada (gart-H15 en el plan, ramas de versión en AGENTS.md y propuestas al flujo)
4. 2026-11-29 — PR #2 fusionado en `main`; gart-H11 abierto con su ficha y las preguntas Q-42 a Q-50.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `bash -n .githooks/pre-commit`, `bash -n .githooks/pre-push`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/doctor.py`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
