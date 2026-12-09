# Changelog

Formato de [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Cada versión tiene su tabla de copia en
`docs/releases/<versión>.vendor.json` (la guarda el CI en el tag; una copia se compara con ella).

## [0.2.0] - sin publicar

Tabla de copia: `docs/releases/0.2.0.vendor.json` (la creará el CI en el tag `v0.2.0`).

### Corregido

- `gart/canon.py` (gart-H16): los objetos se leen con lo que guarda el `dict` y las claves subclase de `str` pasan a `str`
  puro (dos que queden iguales son `canon.duplicate_key`); un entero enorme da `canon.int_range` (o `canon.type` como
  clave) en vez de `ValueError`, y se describe por su longitud en bits; el docstring dice que una surrogate suelta en
  una clave se informa con la ruta del objeto padre.
- `gart/schema.py` (gart-H13): instancias anidadas más de 256 niveles, o esquemas que recurren más de 768 llamadas, dan `depth` en vez de
  `RecursionError`; `pattern`
  traduce `.`, `\s`/`\S`, `[]` y `[^]` como ECMA-262; un NaN o infinito en cualquier punto de la instancia es un error `type` (y el único); sin errores duplicados;
  `check_schema` rechaza ciclos de `$ref` por `allOf`/`if`/`then`/`else` y nombres repetidos en `dependentRequired`,
  cuyo error de forma nombra la entrada mala.

## [0.1.0] - 2026-12-02

Tabla de copia: [`docs/releases/0.1.0.vendor.json`](docs/releases/0.1.0.vendor.json) (la crea el CI en el tag `v0.1.0`).

### Añadido

- Lenguaje de esquemas, validación con errores de código estable y textos es/en, `KindId`, canon y hashes de contenido.
- Referencias `ArtifactRef`, migraciones entre versiones de un `kind` y huellas (`fingerprints.json`).
- CLI `python3 -m gart`: `validate`, `migrate`, `list`, `show`, `hash`, `ref`, `fingerprints`, `vendor` y `--owner`.
- Namespaces (`gart/namespaces.json`) y la regla de que cada repo solo publica los suyos (inv. 12).
- Kit de copia (inv. 11): `gart vendor` (paquete y esquemas ajenos, `--update`), `gart vendor --check`,
  `gart vendor --test` y la plantilla del test del consumidor (`gart/templates/test_vendor.py.tmpl`, solo stdlib).
