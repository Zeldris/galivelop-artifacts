# gart-H21: descripción vigente del namespace `grun` (P-1xkevx)

**Estado:** abierta · **Rama:** `claude/gart-H21` desde `v/0.2.0` → PR a `v/0.2.0` · **Plan:** DDD §7 (fila gart-H21) · **Abierto:** 2026-12-08 · **Pide:** galivelop-runtime, Petición gvsd P-1xkevx (aceptada)

## Objetivo

Cambiar la descripción de `grun` en `gart/namespaces.json` (es/en) y regenerar `docs/namespaces.md`. Hoy dice «escribe
grun.lock/0 con los hashes de modelos y packs cargados»; la vigente, de runtime: «coordinación de máquina: candados y
plazas de recursos (`gpu`, `cpu`), cola, registro de apps, estado y trazas de ejecución».

## Decisión (persona, 2026-12-08, Q-58: a)

Forma reducida, como P-d0qbrn (Q-55): los 8 esquemas de runtime no se copian a gart (invariante 12: cada repo es dueño
de su namespace y los carga con `Registry(carpeta, owner="grun")`). Ya dicho en el Hilo, junto con que `Registry` solo
carga `*.schema.json` (los suyos se llaman `grun.app.0.json`…).

## Comprobar

- El test de la tabla de namespaces comprueba la descripción nueva de `grun` (rojo sin el arreglo).
- La página `docs/namespaces.md` regenerada con su script; el check entero.

## Al acabar

Fusionado el PR en `v/0.2.0`: `gvsd deliver P-1xkevx --commit <sha de la fusión>` y apuntarlo en la bitácora.

## Hecho / falta

- [ ] Test rojo.
- [ ] Descripción es/en y página.
- [ ] Entrega por gvsd.
