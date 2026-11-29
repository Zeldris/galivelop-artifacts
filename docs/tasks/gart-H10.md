# gart-H10: `ArtifactRef`, `gart.common/0` y `License`

**Estado:** hecho (2026-11-29) · **Rama:** `claude/gart-H12` · **Plan:** DDD §4, §5 (inv. 10 y 13), §7 · **Decisiones:** Q-17 a, Q-26 a, Q-27 a

## Objetivo

gart trae `gart/schemas/gart.common.0.schema.json` (`$id` `gart.common/0`) con los `$defs` `ContentHash`,
`ArtifactRef`, `License`, `Timestamp` y `Meta`, y `verify_ref(ref, artifact)` comprueba un `ArtifactRef` contra el
artefacto apuntado (inv. 10). Un consumidor apunta a esos `$defs` como archivo hermano de su carpeta de esquemas
(`gart.common.0.schema.json#/$defs/ArtifactRef`, Q-26 a); la copia la llevará el kit de gart-H11.

## Forma (Q-27 a)

- `ContentHash`: cadena `^sha256:[0-9a-f]{64}$`.
- `ArtifactRef`: objeto cerrado `{kind, hash}`, los dos obligatorios; `kind` casa con el patrón de `KindId`, `hash`
  es un `ContentHash`.
- `License`: objeto cerrado `{spdx, author}`, los dos obligatorios; `author`, cadena no vacía; `spdx`, uno de
  `MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, o
  `LicenseRef-<id>` (`^LicenseRef-[A-Za-z0-9.-]+$`, la forma de SPDX). Sin expresiones (`OR`/`AND`); se amplía en un
  `/1` si un consumidor lo pide (Q-17 a).
- `Timestamp`: cadena UTC ISO 8601 con `Z` (`^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?Z$`).
- `Meta`: objeto.

## Pasos

1. [x] `gart/schemas/gart.common.0.schema.json` y `tests/test_common.py`: el esquema pasa `check_schema` y
   `Registry(gart/schemas).check()`; casos válidos e inválidos de cada `$def`, entre ellos un id SPDX inventado y
   una expresión `MIT OR Apache-2.0` (inv. 13), y un esquema de consumidor en una carpeta temporal que apunta a
   `gart.common.0.schema.json#/$defs/License` como hermano.
2. [x] `verify_ref` (y `artifact_ref(artifact)`, que construye el `{kind, hash}` de un artefacto) con sus códigos
   en `CODES`: ref mal formada, artefacto sin `kind` válido, kind distinto y hash distinto dan códigos distintos
   (inv. 10); exportados en `gart/__init__.py`.
3. [x] DDD §8 sin la pregunta de `License`; quitar su línea de `docs/records/pending.md`.

## Fuera

La copia de `gart.common.0.schema.json` en los consumidores (gart-H11), `gart ref` en la CLI (gart-H6), textos es/en
de los códigos nuevos (catálogo, gart-H6).

## Comprobar

El check del proyecto; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).
