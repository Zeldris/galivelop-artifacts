# gart-H11: kit de copia y namespaces

**Estado:** preguntas (Q-42 a Q-50, sin contestar) · **Rama:** `claude/siguiente-uy3zr4` · **Plan:** DDD §3 (Vendoring), §4 (`gart.vendor/0`, `vendor_check`), §5 (inv. 11 y 12), §6 (kit de copia) · **ADR:** 0002, 0011, 0012, 0014, 0016

## Objetivo

Los nueve consumidores reciben `gart/` (y los esquemas de otros repos) como copia de solo lectura con su
`VENDOR.json`, que generan `gart vendor` y comprueban `gart vendor --check` y un test plantilla sin importar la
copia (inv. 11). Cada repo solo publica esquemas de su namespace, según `gart/namespaces.json`, del que sale la página
de namespaces (inv. 12).

## Decisiones

Pendientes: Q-42 (VENDOR.json), Q-43 (versión y tag), Q-44 (CLI y `vendor_check`), Q-45 (archivos de la copia),
Q-46 (test plantilla), Q-47 (`namespaces.json`), Q-48 (owner en el `Registry`), Q-49 (página), Q-50 (reparto). Cada
una tiene su recomendación en `docs/questions.md`; con las respuestas, aquí van la forma y los pasos, y luego un
`/clear` antes de implementar.

## Fuera

El primer tag y su publicación (lo decide la persona); actualizar las copias de los consumidores (gart-H7, gart-H8);
detectar sin red que se editen a la vez un archivo y su `VENDOR.json` (límite de la inv. 11).

## Comprobar

El check del proyecto; tests de las inv. 11 y 12; cada test nuevo de un arreglo falla sin él (`red-without-fix.sh`).
