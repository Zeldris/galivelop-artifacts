# gart-H20: imports relativos dentro del paquete `gart`

**Estado:** abierta · **Rama:** `claude/gart-H20` desde `v/0.2.0` → PR a `v/0.2.0` · **Plan:** DDD §7 (fila gart-H20) · **Abierto:** 2026-12-08 · **Pide:** galivelop-models, [issue #10](https://github.com/Zeldris/galivelop-artifacts/issues/10)

## Objetivo

Que los imports internos de `gart/` sean relativos (`from .canon import …`), para que un consumidor copie gart tal cual
bajo su propio paquete (gmod quiere `gmod/_vendor/gart`) sin editarlo (invariante 11: copia de solo lectura). Con
imports absolutos, dos consumidores con su `gart` en el mismo entorno se pisan y el commit de `VENDOR.json` deja de regir.

## Decisión (persona, 2026-12-08, Q-59: a)

Aceptada como tarea de `v/0.2.0`. Porqué: el cambio es pequeño (32 imports `gart.` en 8 módulos de `gart/`) y sin él la
copia solo puede ir como paquete `gart` de primer nivel.

## Alcance

- Todos los `from gart.… import` / `import gart…` dentro de `gart/` pasan a relativos. Fuera de `gart/` (tests,
  `scripts/`) siguen absolutos.
- `python3 -m gart` sigue funcionando (`__main__.py` con import relativo).
- Lo que carga archivos del paquete (`locales`, `schemas`, `templates`, `namespaces.json`) lo hace por ruta relativa al
  módulo, no por nombre de paquete; comprobarlo.
- El hash de la copia cambia: `docs/releases/0.2.0.vendor.json` saldrá al publicar 0.2.0.

## Comprobar

- Test nuevo (rojo sin el arreglo, `red-without-fix.sh`): copia gart con `vendor_package` a `<tmp>/x/_vendor/` (con
  `__init__.py` en `x` y `_vendor`), y en un subproceso con `-I` y solo `<tmp>` en `sys.path` importa
  `x._vendor.gart`, valida un esquema y calcula un `content_hash`, sin que exista un `gart` de primer nivel
  (comprobar el motivo: `ModuleNotFoundError: No module named 'gart'` sin el arreglo).
- Un test (o regla de `check`) que falle si vuelve a aparecer un `from gart.` dentro de `gart/`.
- El check entero.

## Al acabar

Fusionado el PR en `v/0.2.0`, comentar en el issue #10 con el commit y cerrarlo.

## Hecho / falta

- [ ] Test rojo.
- [ ] Imports relativos.
- [ ] Comentario y cierre del issue #10.
