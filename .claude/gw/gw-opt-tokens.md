<!-- galivelop-workflow v0.10.2 -->
# gw-opt-tokens — notas del proyecto

Las lee la skill `gw-opt-tokens` antes de proponer nada, y se actualizan cuando la persona aprueba un cambio. El flujo
las crea una vez; desde entonces son del proyecto.

## Herramientas que ya ahorran

<!-- Una línea cada una, con cómo se corre. -->
- `python3 .claude/gw/scripts/recover.py --state` y `--search "<texto>"`: recuperar lo que se llevó una
  compactación.
- `gw-orchestrate-dealer`: el trabajo de más de un paso, repartido a subagentes de contexto limpio.
- `python3 scripts/gart_api.py [módulo...]`: la API pública de `gart/` en poco texto, en vez de leer los módulos.
- `/clear` entre las preguntas de una tarea y su implementación (regla en `AGENTS.md`, retro 2026-11-29).

## Costes conocidos

<!-- Lo que se ha visto que cuesta mucho en este proyecto (archivos grandes leídos enteros, salidas largas...). -->
- `docs/records/ddd-galivelop-artifacts.md` (~245 líneas): se lee por secciones, `grep -n '^## '` y `sed -n` de la
  que haga falta (§7 hitos, §8 preguntas). Entero y 9 veces arrastró 874k tokens en gart-H1/H2/H9.
- Otros repos (el del flujo incluido) siempre por subagente que devuelve el resumen: un `grep` directo arrastró 576k.
- `add_repo`: si falla dos veces, se lee el motivo y se pregunta a la persona; no se reintenta a ciegas (5 de 10
  fallaron).
- Las notas de este archivo solo las lee esta skill: lo que deba cambiar cómo lee la sesión va a `AGENTS.md` o a un
  script (la nota del DDD de la retro anterior no se siguió en gart-H3 a H6).
- Conectores sin uso (Claude Docs y otros): los apaga la persona en `/context`; el arranque fijo (~97,5k por llamada)
  es el 81 % de la entrada.
- Subagentes (gart-H11): los arreglos de una revisión que no tocan ganchos, guardas ni seguridad van a `gw-worker`
  con `sonnet`, no `opus` (30 llamadas, 1,85M en Opus); Opus solo para el revisor. El encargo cita la sección exacta
  del DDD y de la ficha, no el documento.
- Esperar un CI: un solo `send_later` por subida y `ci-status.py` junto con `git status`/`git log` en un comando; sin
  llamadas de solo mirar (10 `ReadNotifications`/`send_later` en gart-H11).

## Ajustes en vigor

- Ventana de compactación automática: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` en `.claude/settings.json`.

## Referencias medidas

<!-- Cifras medidas con las que comparar: fecha, sesión, contexto medio, llamadas, total. -->
- 2026-11-27, rama `ccr-c6c4e060-0l41l0` (gart-H1, H2, H9; `--since 2eca8da`): 124 llamadas, contexto medio 119.867,
  14,9M de entrada en la principal; 9 subagentes, 74 llamadas, 3,3M; total 18,1M.
- 2026-11-29, rama `claude/gart-H12` (gart-H12, H3, H4, H10, H5, H6; 8 sesiones sin compactar): 337 llamadas en la
  principal, contexto medio 55-112k por sesión, 29,7M de entrada en la principal; total con subagentes 39,5M (~6,6M por
  tarea).
- 2026-12-01, rama `claude/siguiente-uy3zr4` (gart-H11, 1 compactación): 93 llamadas en la principal, contexto medio
  116k, 10,8M de entrada (arranque fijo 83k, 72 %); 4 subagentes, 84 llamadas, 5,0M; total 15,8M.
