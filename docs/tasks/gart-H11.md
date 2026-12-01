# gart-H11: kit de copia y namespaces

**Estado:** listo para implementar (Q-42 a Q-50 contestadas el 2026-12-01) · **Rama:** `claude/siguiente-uy3zr4` · **Plan:** DDD §3 (Vendoring), §4 (`gart.vendor/0`, `vendor_check`), §5 (inv. 11 y 12), §6 (kit de copia) · **ADR:** 0002, 0011, 0012, 0014, 0016

## Objetivo

Los nueve consumidores reciben `gart/` (y los esquemas de otros repos) como copia de solo lectura con su
`VENDOR.json`, que generan `gart vendor` y comprueban `gart vendor --check` y un test plantilla sin importar la
copia (inv. 11). Cada repo solo publica esquemas de su namespace, según `gart/namespaces.json`, del que sale la página
de namespaces (inv. 12).

## Decisiones

Todas con la recomendación de `docs/questions.md` (respuesta «a»); el porqué va con cada una.

- **Q-42, `VENDOR.json` (`gart.vendor/0`):** `kind`, `source` (repo), `version`, `role` (`package` | `foreign`) y
  `files` {ruta POSIX relativa: `sha256:<hex>` de `file_hash`}, ordenado; el propio `VENDOR.json` no entra en
  `files`. Se escribe con `json.dumps(indent=2, sort_keys=True)` y salto final. Lo valida
  `gart/schemas/gart.vendor.0.schema.json`. Porqué: diffs legibles y una sola función de hash para todo gart.
- **Q-43, versión:** `__version__ = "0.1.0"` en `gart/__init__.py`, que `VENDOR.json` toma; `CHANGELOG.md` nuevo. El CI,
  en un tag `v*`, comprueba que `__version__` casa con el tag y guarda la tabla en
  `docs/releases/<versión>.vendor.json`, enlazada desde el CHANGELOG. Porqué: la inv. 11 y el ADR 0012 piden una
  tabla publicada por versión con la que comparar una copia. El primer tag lo crea la persona tras fusionar.
- **Q-44, CLI y biblioteca:** `gart vendor <destino>` copia el paquete a `<destino>/gart/`;
  `gart vendor <destino> --foreign <carpeta> --source <repo> --version <texto>` copia esquemas ajenos;
  `gart vendor --check <copia>` verifica (salida 1, nombra cada archivo); un destino que ya existe solo se reemplaza
  con `--update`. Biblioteca: `vendor_check(path) -> list[ValidationError]` con códigos `vendor.modified`,
  `vendor.missing`, `vendor.extra`, `vendor.manifest` y textos es/en. Porqué: misma forma de error que el resto de
  gart y nunca pisar una copia sin pedirlo.
- **Q-45, archivos de la copia:** todo `gart/` salvo `__pycache__` y `*.pyc`, más un `.gitattributes` con `* -text` en
  la raíz de la copia, que entra en `files`. Porqué: un checkout de Windows con autocrlf no cambia los sha256.
- **Q-46, test plantilla:** `gart/templates/test_vendor.py` (unittest, solo `hashlib`/`json`/`os`, sin importar la
  copia) con una lista `COPIES`; `gart vendor --test <ruta>` la escribe en el consumidor con la ruta de la copia. Los
  tests de gart la corren sobre una copia temporal: editar, borrar o añadir da error y lo nombra (inv. 11). Porqué:
  el test no puede fiarse del código que comprueba. La plantilla fuente es `gart/templates/test_vendor.py.tmpl` para que
  pytest no la recoja.
- **Q-47, `gart/namespaces.json`:** `{kind: gart.namespaces/0, namespaces: {ns: {repo, description: {es, en}}}}` con
  los 10 del DDD (gdev, gimg, gvoice, oi, gve, gmod, grun, gforge, gworld, gart); `gcc` no entra y se corrige el
  GLOSSARY. Porqué: el DDD es la fuente; el GLOSSARY estaba mal.
- **Q-48, inv. 12:** `Registry(folder, owner=None)`: con `owner`, en la carga, un `owner` fuera de la tabla o un
  `KindId` de otro namespace es `SchemaError` que nombra archivo y namespace; sin `owner` no se comprueba (copias
  ajenas y herramientas). La CLI gana `--owner NS`. El DDD §4 pasa de `Registry.load(path, owner=...)` a esta firma.
  Porqué: el fallo sale al cargar, donde el repo dueño lo ve, sin romper a quien lee esquemas ajenos.
- **Q-49, página:** `docs/namespaces.md` en español, generada por `scripts/namespaces_page.py` desde
  `gart/namespaces.json`, con `--check` en un test. No es orden de la CLI. Porqué: los consumidores no la necesitan
  y el test impide que se quede vieja.

## Pasos (Q-50)

Cada paso, su commit con el check en verde; revisión de bloque al final.

1. `gart/namespaces.json` (+ esquema `gart.namespaces/0`), `Registry(folder, owner=None)` y `--owner` en la CLI,
   `scripts/namespaces_page.py` y `docs/namespaces.md`, GLOSSARY sin `gcc`, DDD §4 con la firma nueva. Tests de la
   inv. 12.
2. Esquema `gart.vendor/0`, `__version__`, `gart vendor` (paquete, `--foreign`, `--update`), `gart vendor --check` y
   `vendor_check` con sus códigos y textos es/en; `.gitattributes` de la copia. Tests de la inv. 11 desde la CLI y la
   biblioteca.
3. `gart/templates/test_vendor.py` y `gart vendor --test`; test que la corre sobre una copia temporal; `CHANGELOG.md`;
   paso del CI en tags `v*` (versión = tag y `docs/releases/<versión>.vendor.json`).

## Fuera

El primer tag y su publicación (lo decide la persona); actualizar las copias de los consumidores (gart-H7, gart-H8);
detectar sin red que se editen a la vez un archivo y su `VENDOR.json` (límite de la inv. 11).

## Comprobar

El check del proyecto; tests de las inv. 11 y 12; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).
