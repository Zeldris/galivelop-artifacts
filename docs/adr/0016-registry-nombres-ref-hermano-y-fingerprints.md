# ¿Cómo nombra el Registry los esquemas, resuelve `$ref` a otro archivo y fija los estables?

Status: accepted

- **Nombre** (Q-22 c): cada `<nombre>.schema.json` de la carpeta se pide por `<nombre>`, como el `load_schema` de las
  copias; si su `$id` es un `KindId` válido, también por ese `KindId`. Solo los esquemas con `KindId` llevan
  fingerprint (y namespace, en gart-H11).
- **`$ref` a archivo hermano** (Q-23 a): la regla de gvoice. `<nombre>.schema.json` o `<nombre>.schema.json#/puntero`
  en la misma carpeta, sin subcarpetas; el `#/...` dentro del hermano se resuelve contra la raíz del hermano. Se
  rechaza salir de la carpeta (`/`, `\`, `..`) y lo que no es `*.schema.json`. Sin registro, un `$ref` a archivo
  sigue siendo «is not local».
- **Fingerprint** (Q-24 b): `sha256:` del JSON canónico (JCS) del cierre del esquema: el objeto
  `{nombre de archivo: esquema}` con el archivo y todos los hermanos que alcanza por `$ref`. Se guarda en
  `fingerprints.json` de la carpeta (`KindId` → fingerprint), solo para los `/n` con n ≥ 1. Un estable sin entrada,
  con otra huella o una entrada sin esquema es error.

Por qué: los consumidores ya piden sus esquemas por nombre de archivo y renombrarlos rompería gart-H7/H8; la regla
de gvoice es la única probada (6 tests y 7 esquemas reales); un `/1` que apunta a `common.schema.json` cambia de
significado si cambia `common`, y el fingerprint de un solo archivo no lo vería.

Descartado: nombrar solo por `KindId` (obliga a renombrar los archivos de los consumidores); subcarpetas; huella de
un solo archivo; comprobar el namespace del dueño en H4 (va con `gart/namespaces.json` en gart-H11, Q-25 b).

Sección de origen: 2. Lenguaje del dominio, 4. Modelo, 5. Invariantes (2)
