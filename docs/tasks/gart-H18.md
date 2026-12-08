# gart-H18: `tests/copies/` en rojo con los clones de gdev y gvoice

**Estado:** abierta · **Rama:** `claude/gart-H18` desde `v/0.2.0` → PR a `v/0.2.0` · **Plan:** DDD §7 (fila gart-H18) · **Abierto:** 2026-12-08

## Objetivo

Que `tests/copies/` vuelva a verde con los clones vecinos, o que deje claro contra qué rama de cada clon se comprueba.

## Lo visto (2026-12-08, en gart-H17)

Con los clones al lado del repo fallan 4 tests que el CI no ve (no tiene los clones). No vienen de gart: la fusión de
`v/0.2.0` en gart-H17 no toca `gart/` ni `tests/copies/`.

1. **gvoice** (`../galivelop-voice-generator`, rama `v/fonemas-0.5.0`, `9634304`): `common.schema.json#/$defs/sampling/properties/temperature`
   usa `exclusiveMinimum`, y `gart/schema.py:160` la rechaza como palabra no admitida. Fallan
   `test_gvoice.LoadSchemaTests.test_cached_but_callers_get_their_own_copy`, `test_gvoice.RefTests.test_sibling_ref_inside_sibling_uses_its_own_root`
   y `test_real_schemas.RealSchemaTests.test_each_copy_passes_the_registry` (copy `gvoice`).
2. **gdev** (`../galivelop-developer`, rama `claude/gvsd-activar`, `6ade414`): `test_gdev.LoadSchemaTests.test_schemas_folder_is_gdev_schemas`
   (`tests/copies/test_gdev.py:212`) espera `gdev.event/1` y el clon solo tiene `gdev.event/0`.

## Decisión (persona, 2026-12-08)

gart-H17 se da por buena con el check sin las copias (como el CI) y esto va en una tarea aparte. Porqué: los fallos
vienen de los repos vecinos y de la rama en que está cada clon, no del barrido de `gart/cli.py`.

## Preguntas para empezar

- gvoice: ¿admitir `exclusiveMinimum` (y `exclusiveMaximum`) en el subconjunto de JSON Schema de gart, o pedir a gvoice
  que no la use? Lo segundo, por gvsd.
- gdev: ¿`gdev.event/1` está en el `main` de gdev o solo en otra rama? Si el clon debe estar en `main`, el test tiene
  que decir contra qué rama corre (o saltar si el clon está en otra).

## Respuestas (persona, 2026-12-08)

- gvoice (Q-57: a): gart admite `exclusiveMinimum` y `exclusiveMaximum`. Porqué: gvoice las usa en 6 sitios de su
  `main` (`temperature`, `topP`, `msPerChar*` > 0) y prohibirlas cambiaría lo que significan sus esquemas.

## Hecho / falta

- [ ] Responder las preguntas.
- [ ] Un test rojo sin su arreglo por cada cambio en gart.
