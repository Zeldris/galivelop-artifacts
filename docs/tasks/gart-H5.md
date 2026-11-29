# gart-H5: migraciones `/n` → `/n+1` encadenadas y validadas

**Estado:** hecho (2026-11-29) · **Rama:** `claude/gart-H12` · **Plan:** DDD §3 (Migration), §4, §5 (inv. 3), §7 · **Decisiones:** Q-28 a, Q-29 a, Q-30 a, Q-31 a

## Objetivo

`gart/migrate.py` lleva un artefacto de su `kind` (`/n`) a `/m` (m ≥ n) paso a paso, con funciones puras que da el
consumidor, y valida la entrada y la salida de cada paso contra el `Registry`. `check_migrations` comprueba la inv. 3.

## Forma

- **`Migrations(table)`** (Q-28 a): tabla `{KindId de origen (texto): función}`; la función va de `/n` a `/n+1`. Al
  construirla, una clave que no es un `KindId` válido o un valor que no es invocable da `ValueError` (con la clave en
  el mensaje). Sin carga de código desde carpetas: el consumidor la construye en Python. `get(kind)`, `kinds()`
  (orígenes, ordenados).
- **`MigrationError(Exception)`** (Q-30 a): `.code`, `.step` (texto del kind de origen del paso, o `None`) y
  `.errors` (`list[ValidationError]`, vacía si no aplica). Códigos, en `MIGRATE_CODES` de `gart/migrate.py` (no en
  `schema.CODES`; textos es/en en gart-H6):
  - `migrate.input_invalid`: el artefacto no tiene `kind` válido (`errors` vacía) o no valida contra su esquema.
  - `migrate.target`: `to` no es un `KindId` o es de otro `namespace.name`.
  - `migrate.backward`: `to` tiene versión menor que la del artefacto.
  - `migrate.missing`: no hay migración para el kind de un paso.
  - `migrate.failed`: la función lanzó (la excepción original en `__cause__`).
  - `migrate.kind` (Q-29 a): la salida no es un objeto o su `kind` no es `/n+1`.
  - `migrate.output_invalid`: la salida no valida contra `/n+1`.
- **`migrate(artifact, to, registry, migrations) -> dict`**: valida la entrada contra su kind; con `to` igual, devuelve
  una copia profunda. Cada paso llama a la función con una **copia profunda** (la entrada nunca cambia), comprueba el
  `kind` y valida contra `/n+1`. Un esquema que falta en el registro deja pasar el `SchemaError` del `Registry`.
- **`check_migrations(registry, migrations) -> None`** (Q-31 a): `SchemaError` con un problema por línea, en orden
  estable, si:
  - un kind `/n+1` del registro (n+1 ≥ 1, también `/1` desde `/0`) cuyo `/n` está en el registro no tiene migración;
  - un kind `/n` (n ≥ 1) no tiene `/n-1` en el registro pero sí alguna versión menor del mismo `ns.nombre`: hueco
    (`<kind>: no <ns.nombre/n-1> in the registry`); una historia que empieza más arriba no es hueco;
  - un archivo de esquema ilegible (`Registry.unreadable()`): `<archivo>: cannot read the schema`;
  - una migración sale de un kind que no está en el registro o su `/n+1` no está;
  - un elemento de `examples` (anotación de primer nivel) del esquema `/n` no migra a `/n+1` (el código y el paso del
    `MigrationError` en la línea).
- **`Registry.kinds()`**: los textos `KindId` del registro, ordenados (lo usa `check_migrations`).
- **`Registry.unreadable()`**: los archivos de la carpeta que no se pudieron leer, ordenados.
- `migrate` acepta `to` como texto o como `KindId`; un `example` de otro kind que el de origen es un problema.
- Exportados en `gart/__init__.py`: `Migrations`, `MigrationError`, `migrate`, `check_migrations`.

## Pasos

1. [x] `tests/test_migrate.py` en rojo y `gart/migrate.py`: cadena `/1` → `/3`, `to` igual, entrada sin mutar, cada
   código con su caso (comprobando `.code` y `.step`), `ValueError` de la tabla, `check_migrations` (cada problema con
   su línea, `/0` → `/1` exigida, `examples` que no migran), orden estable. Esquemas de prueba en carpetas temporales.
2. [x] `Registry.kinds()` con su test; exportar en `gart/__init__.py`.
3. [x] DDD §4: `migrate(artifact, to, registry, migrations)` y `check_migrations`; GLOSSARY si cambia algo.

## Fuera

`gart migrate` en la CLI y textos es/en de los códigos (gart-H6); migraciones hacia atrás.

## Comprobar

El check del proyecto; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).
