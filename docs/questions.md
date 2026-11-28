# Questions

Questions for the user, one entry each; `python3 .claude/gw/scripts/questions.py` reads and rewrites this
file (format: header of scripts/questions.py). Answer by number: `questions.py answer "5. a, 6. ok"`.

## Q-1
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q7, reglas del JSON canónico: a) basado en RFC 8785 (JCS); b) reglas propias
- Recommendation: a: JCS (RFC 8785) tal cual, orden UTF-16 y números ECMAScript con stdlib; entrada restringida (enteros en ±(2^53-1); NaN, ±Inf, -0 y claves duplicadas rechazados, con loads_strict) (R6)
- Answer: a
- Answered: 2026-11-27

## Q-2
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q8, formato del hash: a) sha256:<hex>; b) hex sin prefijo
- Recommendation: a: sha256:<hex>, también en file_hash (R5)
- Answer: a
- Answered: 2026-11-27

## Q-3
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q9, qué entra en el hash: a) el artefacto entero; b) sin los campos anotados x-gart-volatile; c) sin un campo de sobre fijo meta
- Recommendation: c: campo de sobre fijo meta, definido en gart.common/0, que nunca entra en el hash (R2)
- Answer: c
- Answered: 2026-11-27

## Q-4
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q10, dónde vive gart.common/0: a) dentro del paquete gart; b) cada repo lo copia aparte
- Recommendation: a: dentro del paquete gart
- Answer: a
- Answered: 2026-11-27

## Q-5
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q11, tabla de namespaces: a) docs/namespaces.md; b) nadie la lleva; c) gart/namespaces.json y página generada
- Recommendation: c: gart/namespaces.json como dato del paquete, la página se genera de él; la regla vale al publicar, no al cargar (R4)
- Answer: c
- Answered: 2026-11-27

## Q-6
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q12, versionado y copias: a) semver y tabla de hashes en el CHANGELOG; b) sin tabla; c) semver y VENDOR.json como tabla de la versión
- Recommendation: c: semver; VENDOR.json es la tabla de la versión; el CI de gart la casa con su tag; el CHANGELOG solo enlaza (R3)
- Answer: c
- Answered: 2026-11-27

## Q-7
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q13, cuándo un /0 pasa a /1: a) cuando lo usa un consumidor de otro repo; b) a mano por el repo dueño
- Recommendation: b: lo sube a mano el repo dueño cuando el check de otro repo depende del tipo; que GVE lo lea no cuenta (R7)
- Answer: b
- Answered: 2026-11-27

## Q-8
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: DDD q14 (nueva, de R4), cómo llegan los esquemas de otro repo: a) copia de solo lectura con VENDOR.json; b) ruta a un clon local del otro repo; c) cada consumidor lo resuelve a su manera
- Recommendation: a: copia de solo lectura de los esquemas ajenos, marcada como tal, con su VENDOR.json y comprobada con el mismo kit (R4)
- Answer: a
- Answered: 2026-11-27

## Q-9
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: gw-update 0.9.0→0.9.1, rama: a) la de la sesión (ccr-c6c4e060-0l41l0), que ya lleva gart-H1 sin fusionar; b) una rama nueva claude/gw-update desde main
- Recommendation: a: actualizar en la rama de la sesión, en un commit propio; el PR lleva H1 y la 0.9.1 juntos y la revisión separa los commits
- Answer: a
- Answered: 2026-11-27

## Q-10
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: ¿Aplico apply.py --update (escribe 110 archivos del flujo y migra .claude/gw.json; puede pedir permiso para tocar .claude/settings.json y .githooks/)?
- Recommendation: ok: --update (110 archivos del flujo sin cambios locales y gw.json a 0.9.1)
- Answer: ok
- Answered: 2026-11-27

## Q-11
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: Fusión a mano: a) traer las 2 reglas nuevas de REVIEW.md (tiempo límite que mata el grupo de procesos; un test no depende de que exista lo que comprueba) y subir solo los marcadores del resto (AGENTS, CLAUDE y GLOSSARY solo cambian el marcador); b) otra cosa
- Recommendation: a: añadir las 2 reglas nuevas de REVIEW.md y subir el marcador de AGENTS, CLAUDE, GLOSSARY, REVIEW, la bitácora y gw-opt-tokens.md a v0.9.1 sin generar los .gw-new
- Answer: a
- Answered: 2026-11-27

## Q-12
- Refs:
- Status: answered
- Asked: 2026-11-27
- Question: Para leer las 4 copias en gart-H2, el subagente necesita acceso a galivelop-developer, galivelop-image-generator, galivelop-voice-generator y galivelop-client-catcher (rechazaste add_repo desde la sesión principal): a) lo añado en solo lectura para que lo lea un subagente; b) los clonas tú o me dices otra vía
- Recommendation: a: añadirlos en solo lectura; los lee un subagente Explore haiku que devuelve un resumen con rutas, la sesión principal no los abre
- Answer: a
- Answered: 2026-11-27

## Q-13
- Refs: gart-H2
- Status: answered
- Asked: 2026-11-27
- Question: galivelop-developer no se pudo añadir (el permiso automático lo rechazó; los otros 3 ya están clonados en solo lectura): a) lo autorizas tú (regla de permiso para add_repo o lo añades a la sesión) y lo leo igual; b) se elige la copia más completa entre las 3 y gdev se compara en gart-H3
- Recommendation: a: sin gdev la comparación queda con 3 de 4 copias; gdev es el primer consumidor (gart-H7), así que conviene verla antes de elegir
- Answer: a
- Answered: 2026-11-27

## Q-14
- Refs: gart-H2
- Status: answered
- Asked: 2026-11-27
- Question: Base gvoice para gart-H2: a) solo las palabras clave del alcance del DDD §6 (fuera allOf, if/then/else, maxProperties, dependentRequired y $ref a archivo hermano), con enum no vacío y orden estable de errores de oi; b) además las que usan las copias aunque no estén en la lista (amplía el DDD)
- Recommendation: a: el DDD §6 fija la lista; lo que usan las copias y no está en ella (allOf, if/then/else, maxProperties, dependentRequired) se apunta para gart-H3, donde la tabla gart.diff/0 dirá qué consumidor lo necesita; los $ref a archivo hermano esperan al Registry (gart-H4)
- Answer: a
- Answered: 2026-11-27

## Q-15
- Refs: gart-H9
- Status: answered
- Asked: 2026-11-27
- Question: Floats de magnitud ≥ 2^53 (p. ej. 1e20, 1e300, 9.007199254740992e15) en el canon: a) se rechazan con canon.int_range al leer y al escribir; b) se aceptan como ahora, sin ida y vuelta (canonical_bytes los escribe como dígitos que loads_strict rechaza)
- Recommendation: a: la inv. 9 rechaza los enteros fuera de ±(2^53−1) y todo double de 2^53 o más es entero; con b el canon escribe bytes (1e20 → 100000000000000000000) que su propio loads_strict rechaza, y la regla se salta escribiendo el entero con exponente (9.007199254740992e15). Se pierden los números de magnitud ≥ 2^53, que ningún artefacto actual usa
- Answer: a
- Answered: 2026-11-27

## Q-16
- Refs: gart-H9
- Status: answered
- Asked: 2026-11-27
- Question: Siguiente paso tras gart-H9: a) llevar la rama a main (tres fases: revisión, gw-opt-tokens + retro, marca) o b) seguir con gart-H3 según el orden del plan (o c) gart-H10, como decía la bitácora)
- Recommendation: b) seguir con gart-H3: el plan fija H9 → H3 → H4 → H10 y llevar a main ahora (14 commits, CI verde) obliga a la revisión final y la retro; mejor tras H3/H4 o cuando un consumidor lo pida
- Answer: a
- Answered: 2026-11-27

## Q-17
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-27
- Question: License de gart-H10 (decidir antes de empezarlo): a) lista SPDX corta, sin expresiones, autor obligatorio; b) lista SPDX entera con expresiones; c) otra
- Recommendation: a) MIT/Apache-2.0/BSD/ISC/CC-BY/CC0 como lista corta, sin expresiones OR/AND en /0, autor obligatorio; se amplía en un /1 si un consumidor lo pide
- Answer: a
- Answered: 2026-11-28

## Q-18
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-28
- Question: Los esquemas actuales usan palabras clave fuera del DDD §6: gimg maxProperties (brand-sheet, project-config) y dependentRequired (order); gvoice allOf + if/then (order, effect-chain). ¿a) se añaden las cuatro a gart (más else, por simetría) y se amplía el §6; b) los consumidores reescriben esos esquemas; c) otra?
- Recommendation: a: sin ellas, 3 esquemas de gimg y 2 de gvoice no pasan check_schema (inv. 8) y no se pueden reescribir sin perder reglas; son ~60 líneas de stdlib con su test; se amplía §6 y se apunta en gart.diff/0 qué consumidor pide cada una
- Answer: a
- Answered: 2026-11-28

## Q-19
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-28
- Question: gvoice usa $ref a un archivo hermano (common.schema.json) en 7 de sus 9 esquemas, y eso es del Registry (gart-H4). ¿a) H3 se cierra con esos 7 pendientes de H4 (marcados en gart.diff/0) y gvoice se comprueba entero en H4; b) se adelanta a H3 un $ref a archivo hermano mínimo; c) otra?
- Recommendation: a: H3 se cierra con gdev, oi y gimg (los $ref de common.schema.json son del Registry); gvoice pasa entero al cerrar H4, y se apunta en gart.diff/0 y en el plan
- Answer: a
- Answered: 2026-11-28

## Q-20
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-28
- Question: gart-H3 pide que los tests de las cuatro copias pasen contra gart: gdev y gimg pasan; gvoice falla 331 solo por $ref a archivo hermano (gart-H4) y oi 37 por forma del error (D24, D28, D31, D32). a) cerrar H3 así, con gvoice comprobado de nuevo al cerrar H4 y oi al migrar; b) dejar H3 abierto hasta que pasen las cuatro
- Recommendation: a: gdev y gimg ya pasan enteras; gvoice solo falla por los $ref externos, que son el criterio de gart-H4, y oi por forma, que se adapta al migrar oi; esperar a que pasen las cuatro deja H3 abierto hasta H4
- Answer: a
- Answered: 2026-11-28

## Q-21
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-28
- Question: D31: oi espera `actual` en el error type y `property` en required y additionalProperties; gart da `name` y type sin `actual`. a) gart añade `actual` al error type y se queda con `name`; b) gart no cambia y oi adapta todo; c) gart adopta los nombres de oi
- Recommendation: a: `actual` lo usan los mensajes de oi y es barato; los nombres se quedan en `name` (lo usan gdev, gimg y gvoice) y oi cambia dos plantillas
- Answer: a
- Answered: 2026-11-28

## Q-22
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-28
- Question: gart-H4, nombre de un esquema en una carpeta del Registry: a) la ruta <ns>.<nombre>/<n>.json da el KindId (como gart/schemas/gart.diff/0.json) y el title debe coincidir; b) el KindId va en $id dentro del archivo y el nombre del archivo es libre; c) otra
- Recommendation: a: es la forma que ya usa gart/schemas/gart.diff/0.json; el KindId sale de la ruta y no se repite dentro del archivo
- Answer: a
- Answered: 2026-11-28

## Q-23
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-28
- Question: gart-H4, $ref entre esquemas: a) por KindId ('gart.common/0#/$defs/ContentHash'), resuelto en el Registry, más el archivo hermano de la misma carpeta ('common.schema.json#/...', sin '/' ni '..') para las copias actuales; b) solo por ruta relativa de archivo; c) solo por KindId (gvoice cambia sus $ref al migrar)
- Recommendation: a: un KindId no depende de dónde esté la carpeta; los *.schema.json hermanos de gvoice se aceptan solo como archivos sin KindId hasta migrar gvoice (gart-H8), y así gvoice pasa entero al cerrar H4
- Answer: a
- Answered: 2026-11-28

## Q-24
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-28
- Question: gart-H4, fingerprints de los esquemas estables: a) fingerprints.json en cada carpeta de esquemas, {KindId: 'sha256:<hex>'} del esquema canónico (JCS), solo para /n≥1, escrito por Registry.pin() y comprobado por Registry.load; b) dentro del VENDOR.json; c) en gart/namespaces.json
- Recommendation: a: un archivo por carpeta, hecho con una orden y comprobado al cargar; los /0 no tienen fingerprint porque pueden cambiar sin migración; un /n≥1 sin entrada es error (falla cerrado)
- Answer: a
- Answered: 2026-11-28

## Q-25
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-28
- Question: gart-H4, alcance: a) entra gart/namespaces.json (los diez namespaces del DDD, con su repo) y gart/schemas/gart.common/0.json (ContentHash, ArtifactRef, License, Timestamp, Meta), y Registry.validate(artefacto) toma el KindId del campo 'schema' (el de gart.diff/0); b) solo el Registry, y namespaces y gart.common en otro hito
- Recommendation: a: la tabla de ADR 0011 hace falta para el test de la invariante 12, y gart.common/0 llega en el mismo hito porque es el primer esquema propio al que otros apuntan por KindId
- Answer: a
- Answered: 2026-11-28

## Q-26
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-28
- Question: gart-H5, cómo se da de alta una migración: a) función Python registrada con Registry.add_migration('ns.nombre/n', fn), de /n a /n+1; gart comprueba que los dos kinds están cargados, que son versiones seguidas del mismo tipo y que no hay otra para ese /n; b) migraciones declarativas en JSON (renombrar, quitar, fijar campos) dentro de la carpeta de esquemas; c) un migrations.py en la carpeta que gart importa al cargarla
- Recommendation: a: el DDD define Migration como función pura; un formato JSON de operaciones sería otro lenguaje que mantener, e importar un módulo desde una carpeta de esquemas ejecutaría código que viene con los datos
- Answer: a
- Answered: 2026-11-28

## Q-27
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-28
- Question: gart-H5, qué /n+1 exigen migración (inv. 3): a) solo cuando /n es estable (n ≥ 1); de /0 a /1 es opcional; Registry.check_migrations() devuelve las que faltan y el check del repo dueño la llama; b) también de /0 a /1; c) ninguna obligada, solo se valida la que exista
- Recommendation: a: /0 puede cambiar sin migración, así que una de /0 a /1 no tendría contra qué fijarse; como las migraciones se registran en código después de cargar las carpetas, la comprobación es una llamada que el check del repo dueño hace al final
- Answer: a
- Answered: 2026-11-28

## Q-28
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-28
- Question: gart-H5, qué ejemplos prueba add_migration (inv. 3): a) los examples de primer nivel del esquema /n más los que se pasen con add_migration(..., samples=[...]); cada uno valida contra /n, se migra y la salida valida contra /n+1; sin ninguno, SchemaError (falla cerrado); b) solo los examples del esquema; c) no prueba nada al registrar, solo en el test del repo dueño
- Recommendation: a: un /1 ya fijado sin examples no puede ganarlos sin cambiar su fingerprint, así que hace falta poder pasar muestras; exigir al menos una deja la inv. 3 siempre probada
- Answer: a
- Answered: 2026-11-28

## Q-29
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-28
- Question: gart-H5, qué hace migrate(artifact, to, registry) ante un fallo: a) lanza MigrationError con su código (migration_missing, migration_backwards, migration_input_invalid, migration_output_invalid, migration_impure: la función cambió su entrada), el paso (/n → /n+1) y la lista de ValidationError; la migración escribe ella el nuevo campo schema y gart comprueba que es /n+1; migrar al mismo kind devuelve una copia; b) devuelve (artefacto, errores), como validate
- Recommendation: a: migrate devuelve un artefacto, y uno a medio migrar no sirve a nadie; el código y el paso dicen qué arreglar, y la lista de ValidationError reutiliza el catálogo de H6
- Answer: a
- Answered: 2026-11-28
