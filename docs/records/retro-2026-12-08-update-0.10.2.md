# Retro: actualización del flujo 0.9.1 → 0.10.2 (`/gw-update`)

**Estado:** aprobada por la persona el 2026-12-08 y aplicada (P3, P4); P1 y P2 aprobadas y anotadas para el flujo (`## For Galivelop-workflow`).

Sesión: `/gw-update` sobre `claude/siguiente-uy3zr4`; 40 llamadas, contexto medio 111k, sin compactaciones. Commits:
`08d19bc` (WIP), `2b282c5` (fusión con `origin`), `e726f18` (gancho duplicado fuera). CI de `e726f18` en verde.

## Qué fue bien

- El simulacro (`--dry-run --summary`) bastó para decidir; el diff de `AGENTS.md` y `CLAUDE.md` lo leyó un `gw-worker` con Haiku (2 llamadas) y devolvió la tabla pedida.
- `apply.py --check` sale en 0, `doctor.py` en verde, check completo del `pre-push` en verde.
- La revisión de código (fase 1) era trivial: solo copia del flujo, `version`, dos claves vacías fuera y acciones del CI fijadas por SHA. Sin hallazgos.

## Candidatos

**P1 (general, al flujo): `apply.py` debería sustituir la entrada antigua del gancho `review-before-main.sh`.**
Dejó el matcher viejo `^mcp__github__(create_pull_request|…)$|^Bash$` («lo conserva por ser más ancho») y `doctor.py`
dio `FAIL` por registrarlo dos veces. Resultado: el `pre-push` rechazó el push y hubo que pedir permiso para editar
`settings.json`. Propuesta: que `apply.py` reconozca el matcher de la `0.9.x` y lo reemplace (o lo avise como `FAIL`
con la orden exacta). Riesgo: ninguno si solo toca entradas cuyo comando es el del propio flujo.

**P2 (general, al flujo): `gw-update`, paso 1, que el clon del flujo lo haga un subagente.**
`add_repo` en la sesión principal devolvió 1.245 tokens que arrastraron 46k, y el CHANGELOG leído con `sed`/`awk`
arrastró 88k. `changelog.py` (nuevo en 0.10.2) ya cubre lo segundo; falta que la skill diga que el clon y la lectura
del rango los hace un subagente que devuelve las entradas del idioma. Riesgo: ninguno.

**P3 (proyecto): la celda «Siguiente paso» de `docs/handoff.md` pasa de 800 caracteres** (aviso del `commit-msg`:
921). Propuesta: mover a la sección «Hecho» lo del tag `v0.1.0` ya movido y dejar en la celda solo el cierre de esta
actualización y gart-H7/H8. Riesgo: ninguno. Coste: un `handoff.py done` y una edición.

**P4 (proyecto, avisos que ya existían): `AGENTS.md` tiene 162 líneas** (aviso sobre 150) **y `tests/copies/` no corre
en el `check`.** Propuesta: no tocar `AGENTS.md` en esta tarea (las 12 líneas son las «Ramas de versión» y «Reglas del
proyecto», propias) y listar `tests/copies` en `doctorTestDirsIgnore`, que la persona los corre con los clones (ya es
un pendiente de la bitácora). Riesgo: ninguno; el aviso del tamaño queda abierto a propósito.

## Barrido de leves

No se propone: esta tarea no cierra un bloque ni una versión del proyecto.

## For Galivelop-workflow

- P1: `apply.py` reemplaza o falla con orden exacta ante el matcher antiguo de `review-before-main.sh`.
- P2: `gw-update` paso 1 manda el clon del flujo y la lectura del CHANGELOG (`changelog.py`) a un subagente.
