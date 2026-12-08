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
- Answered: 2026-11-29

## Q-18
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-29
- Question: Alcance de gart-H3: a) ampliar el DDD §6 con allOf, if/then/else, maxProperties y dependentRequired (los usan gimg y gvoice) y portarlas de sus copias; b) dejar el §6 como está: gimg y gvoice reescriben esos esquemas en H8 y las comprobaciones pasan a su código (como hizo gdev con oneOf); c) portar ahora solo los tests y saltar los de esas palabras, decidir en H8
- Recommendation: a: gimg usa maxProperties (4) y dependentRequired (2) y gvoice allOf e if/then/else (order, effect-chain) en sus esquemas reales; sin ellas no migran en gart-H8 y la regla «gana la más estricta» (inv. 8) no puede aplicarse a lo que gart no valida. Son cuatro palabras clave pequeñas de la misma familia; oneOf/anyOf siguen fuera (gdev ya los evita)
- Answer: a
- Answered: 2026-11-29

## Q-19
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-29
- Question: E8, $ref "#" (la raíz): gart lo admite, gimg y gdev lo rechazan (exigen "#/"). a) se rechaza (gana la más estricta, ADR 0005); b) se admite y se apunta como excepción en gart.diff/0
- Recommendation: b: la regla de ADR 0005 apunta a rechazar, pero ningún esquema real usa $ref "#" y un esquema recursivo desde la raíz es legítimo; rechazarlo solo copia una limitación de gimg/gdev (exigen "#/" porque su resolver no trata la raíz), no una regla de validación. Se apunta en gart.diff/0 como excepción con su motivo
- Answer: b
- Answered: 2026-11-29

## Q-20
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-29
- Question: E10, subesquemas booleanos (true/false): gart, gimg, gvoice y gdev los admiten; oi los rechaza. a) se rechazan (gana la más estricta); b) se admiten y se apunta como excepción en gart.diff/0
- Recommendation: b: los subesquemas booleanos son JSON Schema estándar y gimg, gvoice y gdev los fijan con tests (test_false_schema); oi los rechaza porque su check exige dict, y sus 84 esquemas no los usan, así que admitirlos no rompe a oi. Se apunta como excepción en gart.diff/0
- Answer: b
- Answered: 2026-11-29

## Q-21
- Refs: gart-H3
- Status: answered
- Asked: 2026-11-29
- Question: Test de la inv. 8 (los esquemas actuales de cada copia pasan check_schema; hoy 113 de 120, los 7 de gvoice con $ref a archivo hermano esperan a H4): a) copiar los esquemas a tests/copies/schemas/ como datos fijos (~600 KB, 120 archivos) y probarlos en el CI; b) test que lee los clones locales y se salta sin ellos (el CI no los tiene), con la medida apuntada, y la prueba permanente pasa a cada consumidor en gart-H7/H8; c) otra
- Recommendation: b: copiar 120 esquemas (~600 KB) como datos de test envejece en cuanto un consumidor cambia uno, y en gart-H7/H8 cada consumidor corre sus esquemas contra su copia de gart en su propio CI, que es la garantía buena; hasta entonces basta el test que salta sin los clones, la medida apuntada (113 de 120, los 7 restantes por H4) y una línea en el plan de H8
- Answer: b
- Answered: 2026-11-29

## Q-22
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-29
- Question: Cómo se nombra un esquema en el Registry: a) solo por KindId, con el archivo <ns>.<nombre>.<n>.schema.json (como gart.diff.0.schema.json); b) solo por el nombre del archivo sin .schema.json, como el load_schema de las copias; c) por el nombre del archivo y, si su $id es un KindId válido, también por KindId
- Recommendation: c: los consumidores ya llaman load_schema("order") por el nombre del archivo (gimg, gvoice, gdev, oi) y renombrar sus archivos rompería H7/H8; el KindId en $id (como ya hace gdev con 12 esquemas) da get(KindId) y es lo único que lleva fingerprint y namespace; un $id que no es KindId (oi) o su ausencia (gimg, gvoice) deja el esquema solo por nombre
- Answer: c
- Answered: 2026-11-29

## Q-23
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-29
- Question: $ref a archivo hermano: a) la regla de gvoice tal cual: <kebab>.schema.json[#/puntero] en la misma carpeta, el # dentro del hermano se resuelve contra su propia raíz, se rechaza salir de la carpeta (../, /, \) y lo que no es *.schema.json; b) además subcarpetas; c) otra
- Recommendation: a: es el único comportamiento probado (6 tests de gvoice y sus 7 esquemas reales) y cabe en una carpeta plana sin red (inv. 6); el registro pasa a ser el resolvedor de validate(instance, schema, registry=None), sin registro un $ref a archivo sigue dando «is not local»
- Answer: a
- Answered: 2026-11-29

## Q-24
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-29
- Question: Fingerprint de un esquema estable (inv. 2): a) sha256 del JSON canónico de ese archivo solo; b) sha256 del cierre: el archivo y los hermanos que alcanza por $ref; los dos se guardan en schemas/fingerprints.json (KindId → sha256:...) junto a los esquemas y solo para /n≥1
- Recommendation: b: un /1 estable que hace $ref a common.schema.json cambia de significado si cambia common; el fingerprint del cierre (el esquema y los archivos que alcanza, en JSON canónico) lo detecta, y los /0 no se fijan. Un /n≥1 sin entrada es error, así que publicar un estable obliga a fijarlo (la orden que escribe fingerprints.json llega con la CLI en H6; en H4, una función)
- Answer: b
- Answered: 2026-11-29

## Q-25
- Refs: gart-H4
- Status: answered
- Asked: 2026-11-29
- Question: Namespace del dueño (inv. 12, Registry.load(path, owner=...)): a) se hace en H4 con el prefijo del KindId y copias ajenas marcadas; b) se deja entero para gart-H11, que trae gart/namespaces.json
- Recommendation: b: la tabla gart/namespaces.json y la inv. 12 son de gart-H11 según el plan; en H4 Registry.load no toma owner, y añadirlo después no rompe a nadie porque ningún consumidor usa el registro hasta H7
- Answer: b
- Answered: 2026-11-29

## Q-26
- Refs: gart-H10
- Status: answered
- Asked: 2026-11-29
- Question: Cómo apunta un esquema de otro repo a gart.common/0, si $ref solo llega a archivos hermanos (ADR 0016): a) el consumidor tiene una copia de gart.common.0.schema.json en su carpeta y la apunta como hermano; b) el Registry resuelve un prefijo reservado (p. ej. "gart.common/0#/$defs/X") contra el esquema que trae el paquete; c) otra
- Recommendation: a) el kit de copia (gart-H11) deja gart.common.0.schema.json en la carpeta de esquemas del consumidor y se apunta como hermano (gart.common.0.schema.json#/$defs/ArtifactRef): no toca ADR 0016, entra en el fingerprint del /1 que lo use y gworld lo tiene ya con la copia de esquemas ajenos
- Answer: a
- Answered: 2026-11-29

## Q-27
- Refs: gart-H10
- Status: answered
- Asked: 2026-11-29
- Question: Forma de License y de ArtifactRef en gart.common/0: a) License {spdx, author} con la lista corta de 8 ids (MIT, Apache-2.0, BSD-2/3-Clause, ISC, CC0-1.0, CC-BY-4.0, CC-BY-SA-4.0) o LicenseRef-*; ArtifactRef {kind, hash} cerrado; b) otros nombres de campo o lista; c) otra
- Recommendation: a) License = {"spdx": "MIT" | ... | "LicenseRef-<id>", "author": "<texto no vacío>"}, additionalProperties false; lista corta MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, CC0-1.0, CC-BY-4.0, CC-BY-SA-4.0; ArtifactRef = {kind, hash} sin más campos
- Answer: a
- Answered: 2026-11-29

## Q-28
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-29
- Question: gart-H5: ¿cómo da un consumidor sus migraciones (son funciones Python, no JSON)?
- Recommendation: a: un objeto Migrations en Python que el consumidor construye (Migrations({'ns.x/1': fn})) y pasa a migrate(artifact, to, registry, migrations); b: un Registry.add_migration(); c: un migrations.py en la carpeta de esquemas que gart importa. Recomiendo a: el Registry sigue siendo solo datos de carpeta, no se importa código de una carpeta (inv. 6, sin ejecutar nada ajeno) y el test del consumidor pasa su tabla
- Answer: a
- Answered: 2026-11-29

## Q-29
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-29
- Question: gart-H5: ¿quién pone el kind /n+1 en la salida de cada paso?
- Recommendation: a: la función devuelve el artefacto con kind = /n+1 y migrate lo comprueba (código migrate.kind si no); b: migrate pone el kind solo. Recomiendo a: la función es dueña de toda la salida y el error se ve; migrate le pasa una copia profunda para que nunca mute la entrada
- Answer: a
- Answered: 2026-11-29

## Q-30
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-29
- Question: gart-H5: ¿cómo falla migrate?
- Recommendation: a: migrate lanza MigrationError con .step (kind de origen), .code (migrate.input_invalid, migrate.output_invalid, migrate.missing, migrate.kind, migrate.backward, migrate.failed si la función lanza) y .errors (los ValidationError); b: devuelve (artefacto, errores). Recomiendo a: un paso inválido no tiene salida útil, y los códigos irán al catálogo en gart-H6
- Answer: a
- Answered: 2026-11-29

## Q-31
- Refs: gart-H5
- Status: answered
- Asked: 2026-11-29
- Question: gart-H5: ¿cómo se comprueba la inv. 3 («cada /n+1 estable tiene su migración y su salida valida»)?
- Recommendation: a: check_migrations(registry, migrations) comprueba la inv. 3: todo /n+1 (n+1>=1) del registro cuyo /n también está tiene su migración, toda migración apunta a kinds que existen, y cada examples del esquema /n migrado valida contra /n+1; también /0 -> /1. b: igual pero sin exigir la de /0 -> /1. Recomiendo a: la inv. 3 dice «cada /n+1 estable» y /1 lo es; los examples son la anotación que ya admitimos
- Answer: a
- Answered: 2026-11-29

## Q-32
- Refs: gart-H6
- Status: answered
- Asked: 2026-11-29
- Question: gart-H6: ¿forma y claves del catálogo? a) JSON planos gart/locales/{es,en}.json con str.format y claves schema.<code>, <code> de las excepciones y cli.*; b) un dict en Python; c) otra
- Recommendation: a: gart/locales/{es,en}.json planos con marcadores de str.format, como gimg/gvoice/gdev (mismos textos y {path}, {name}, {expected}: las copias de los consumidores no cambian de mensajes); clave schema.<code> para un ValidationError (también schema.ref.*), el .code tal cual para las excepciones (canon.*, kind_id.*, migrate.*) y cli.* para los textos de la CLI; un test comprueba la inv. 5 (mismas claves y marcadores) y que cada código de CODES, MIGRATE_CODES, canon y kind_id tiene su clave
- Answer: a
- Answered: 2026-11-29

## Q-33
- Refs: gart-H6
- Status: answered
- Asked: 2026-11-29
- Question: gart-H6: ¿API y elección de idioma? a) gart/i18n.py: t() y format_error(err, lang=None); --lang > GART_LANG > locale > en; b) sin variables de entorno, solo parámetro; c) otra
- Recommendation: a: gart/i18n.py con t(key, lang=None, **params) y format_error(err, lang=None) como las copias; idioma: parámetro, luego GART_LANG, luego LC_ALL/LC_MESSAGES/LANG (es* → es), por defecto en; clave que falta → la del en y si no la clave misma (la inv. 5 lo hace imposible en gart, pero no rompe a quien copie un catálogo viejo)
- Answer: a
- Answered: 2026-11-29

## Q-34
- Refs: gart-H6
- Status: answered
- Asked: 2026-11-29
- Question: gart-H6: ¿qué errores se traducen? a) ValidationError, MigrationError, CanonError y KindIdError (los dos últimos ganan .params); SchemaError sigue en inglés sin código; b) también SchemaError, con códigos nuevos; c) otra
- Recommendation: a: CanonError y KindIdError ganan .params (dict, por defecto {}; p. ej. {'key': ...} en canon.duplicate_key) para que el catálogo pueda decir lo mismo que el texto inglés actual sin romper la firma; SchemaError se queda sin código y en inglés (es un error del autor del esquema, no de los datos; la CLI lo imprime tal cual) y se apunta en pendientes por si un consumidor lo pide
- Answer: a
- Answered: 2026-11-29

## Q-35
- Refs: gart-H6
- Status: answered
- Asked: 2026-11-29
- Question: gart-H6: ¿forma de la CLI? a) python3 -m gart, órdenes validate/migrate/list/show/hash/ref/fingerprints, --schemas, --lang con prescan, --json, salida 0/1/2; vendor en H11; b) otra lista u otros códigos de salida
- Recommendation: a: python3 -m gart (gart/__main__.py y gart/cli.py con main(argv=None) -> int), sin pyproject todavía (los consumidores copian el paquete, H11); órdenes de este hito: validate, migrate, list, show, hash, ref y fingerprints [--write|--check] (la que pidió gart-H4 para fingerprints.json); vendor queda para gart-H11; --schemas DIR (por defecto la carpeta gart/schemas del paquete), --lang es|en con prescan para que la ayuda salga en ese idioma, --json para salida de máquina; salida 0 bien, 1 datos inválidos o comprobación fallida, 2 uso o SchemaError
- Answer: a
- Answered: 2026-11-29

## Q-36
- Refs: gart-H6
- Status: answered
- Asked: 2026-11-29
- Question: gart-H6: ¿cómo recibe gart migrate las migraciones, que son funciones Python? a) --migrations modulo:NOMBRE importa un Migrations nombrado por el usuario; b) sin gart migrate en la CLI por ahora; c) otra
- Recommendation: a: gart migrate <archivo> --to <kind> --migrations paquete.modulo:NOMBRE importa un objeto Migrations que el usuario nombra a mano (código suyo, explícito: no se importa nada de la carpeta de esquemas, Q-28); sin --migrations, solo vale --to igual al kind actual y si no da migrate.missing; b) gart migrate fuera de la CLI hasta que un consumidor lo pida
- Answer: a
- Answered: 2026-11-29

## Q-37
- Refs:
- Status: answered
- Asked: 2026-11-29
- Question: Retro H12-H6, T1: ¿pedir /clear tras el commit de la ficha con las respuestas, antes de implementar? (ahorro ~1,5-2M por tarea)
- Recommendation: sí: una línea en AGENTS.md; la ficha ya guarda cada respuesta
- Answer: sí
- Answered: 2026-11-29

## Q-38
- Refs:
- Status: answered
- Asked: 2026-11-29
- Question: Retro H12-H6, T2: ¿script del proyecto que imprime la API pública de gart/ (firmas, primera línea del docstring, CODES)?
- Recommendation: sí: scripts/gart-api.py con su test, en esta rama
- Answer: sí
- Answered: 2026-11-29

## Q-39
- Refs:
- Status: answered
- Asked: 2026-11-29
- Question: Retro H12-H6, T3: ¿rellenar «Reglas del proyecto» de AGENTS.md con la lectura del DDD por secciones y el mapa de T2?
- Recommendation: sí: dos punteros en Reglas del proyecto de AGENTS.md
- Answer: sí
- Answered: 2026-11-29

## Q-40
- Refs:
- Status: answered
- Asked: 2026-11-29
- Question: Retro H12-H6, candidato 1: ¿barrido de gart/schema.py como gart-H13 con sus seis leves?
- Recommendation: sí, los seis, antes de gart-H7
- Answer: sí
- Answered: 2026-11-29

## Q-41
- Refs:
- Status: answered
- Asked: 2026-11-29
- Question: Retro H12-H6, flujo: ¿dejar para Galivelop-workflow ci-status.py --wait y el aviso sobre las notas de gw-opt-tokens.md?
- Recommendation: sí: queda en el archivo de la retro para gw-harvest
- Answer: sí
- Answered: 2026-11-29

## Q-42
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, VENDOR.json (gart.vendor/0): ¿qué campos y formato?
- Recommendation: a: kind gart.vendor/0, source (repo), version, role package|foreign, files {ruta POSIX relativa: sha256:<hex> de file_hash}, ordenado; el propio VENDOR.json fuera de files; escrito con json.dumps(indent=2, sort_keys=True) y salto final (diffs legibles); gart/schemas/gart.vendor.0.schema.json lo valida
- Answer: a
- Answered: 2026-12-01

## Q-43
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, versión de gart: no hay ni __version__ ni tags ni CHANGELOG. ¿Cómo se fija la versión y cómo casa el CI la tabla con su tag (inv. 11, ADR 0012)?
- Recommendation: a: __version__ = "0.1.0" en gart/__init__.py; VENDOR.json la toma; CHANGELOG.md nuevo; el CI, en un tag v*, comprueba que __version__ casa con el tag y guarda la tabla en docs/releases/<versión>.vendor.json, que el CHANGELOG enlaza; crear el primer tag lo decides tú tras fusionar
- Answer: a
- Answered: 2026-12-01

## Q-44
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, CLI y biblioteca del kit: ¿forma de gart vendor, --check y vendor_check?
- Recommendation: a: gart vendor <destino> copia el paquete a <destino>/gart/; gart vendor <destino> --foreign <carpeta> --source <repo> --version <texto> copia esquemas ajenos; gart vendor --check <copia> verifica (salida 1 y nombra cada archivo); un destino que ya existe se reemplaza solo con --update; biblioteca: vendor_check(path) -> list[ValidationError] con códigos vendor.modified, vendor.missing, vendor.extra, vendor.manifest y sus textos es/en
- Answer: a
- Answered: 2026-12-01

## Q-45
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, copia del paquete: ¿qué archivos entran?
- Recommendation: a: todo lo de gart/ salvo __pycache__ y *.pyc (los .py, locales, schemas, namespaces.json y la plantilla), más un .gitattributes '* -text' en la raíz de la copia, que entra en files: así un checkout de Windows con autocrlf no cambia los sha256
- Answer: a
- Answered: 2026-12-01

## Q-46
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, test plantilla del consumidor: ¿dónde vive y cómo llega?
- Recommendation: a: plantilla gart/templates/test_vendor.py (unittest, solo hashlib/json/os, sin importar la copia) con una lista COPIES; gart vendor --test <ruta> la escribe en el consumidor con la ruta de la copia; los tests de gart la corren sobre una copia temporal: editar, borrar o añadir da error y lo nombra (inv. 11)
- Answer: a
- Answered: 2026-12-01

## Q-47
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, gart/namespaces.json: ¿forma y qué namespaces (el GLOSSARY nombra gcc, el DDD no)?
- Recommendation: a: gart/namespaces.json {kind: gart.namespaces/0, namespaces: {ns: {repo, description: {es, en}}}} con los 10 del DDD (gdev, gimg, gvoice, oi, gve, gmod, grun, gforge, gworld, gart); gcc no entra y se corrige el GLOSSARY
- Answer: a
- Answered: 2026-12-01

## Q-48
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, inv. 12: ¿dónde y cómo se comprueba el namespace del dueño?
- Recommendation: a: Registry(folder, owner=None): con owner, en la carga, owner fuera de la tabla o un KindId de otro namespace es SchemaError que nombra archivo y namespace; sin owner no se comprueba (copias ajenas y herramientas); la CLI gana --owner NS; DDD §4 pasa de Registry.load(path, owner=...) a esta firma
- Answer: a
- Answered: 2026-12-01

## Q-49
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, la página de namespaces: ¿dónde y cómo se genera?
- Recommendation: a: docs/namespaces.md en español, generada por scripts/namespaces_page.py desde gart/namespaces.json, con --check en un test para que no se quede vieja; no es orden de la CLI porque los consumidores no la necesitan
- Answer: a
- Answered: 2026-12-01

## Q-50
- Refs: gart-H11
- Status: answered
- Asked: 2026-11-29
- Question: gart-H11, reparto: ¿cómo se parte el hito?
- Recommendation: a: una ficha y tres pasos con su commit: 1) namespaces.json, owner y página; 2) gart.vendor/0, vendor, --check y vendor_check; 3) plantilla del test, CHANGELOG y CI del tag; revisión de bloque al final
- Answer: a
- Answered: 2026-12-01

## Q-51
- Refs: gart-H11
- Status: answered
- Asked: 2026-12-01
- Question: gart-H11, gart/namespaces.json: el DDD no da el repo de gve, gmod, grun, gforge y gworld; el subagente puso el propio namespace como repo. ¿Cuáles son los nombres reales de esos cinco repos?
- Recommendation: a: los nombres reales que me des; hasta entonces quedan como están (el nombre del namespace) y no afectan a nada que se compruebe
- Answer: a: gve=galivelop-evaluator, gmod=galivelop-models, grun=galivelop-runtime, gforge=galivelop-forge, gworld=galivelop-worlds
- Answered: 2026-12-02

## Q-52
- Refs: gart-H11
- Status: answered
- Asked: 2026-12-02
- Question: Release v0.1.0: ¿sobre qué commit va el tag? v/0.1.0 (37f7449) no tiene aún la corrección de gart/namespaces.json (Q-51) que sigue en claude/siguiente-uy3zr4, y H7/H8 siguen abiertos.
- Recommendation: a: primero un PR de claude/siguiente-uy3zr4 a v/0.1.0 (trae gart/namespaces.json de Q-51, que entra en la tabla de copia) y luego el tag sobre la punta de v/0.1.0; b: esperar a cerrar la versión (H7, H8) y etiquetar main tras el PR v/0.1.0 -> main
- Answer: a
- Answered: 2026-12-02

## Q-53
- Refs: gart-H11
- Status: answered
- Asked: 2026-12-02
- Question: Release v0.1.0: ¿se cierra la sección del CHANGELOG ('sin publicar' -> fecha) y se usa como notas de la release?
- Recommendation: a: sí, un commit que pone la fecha de hoy en '## [0.1.0]' del CHANGELOG, y las notas de la release de GitHub son esa sección tal cual
- Answer: a
- Answered: 2026-12-02

## Q-54
- Refs: gart-H11
- Status: answered
- Asked: 2026-12-02
- Question: Release v0.1.0: ¿quién crea el tag y la release de GitHub, y quién sube docs/releases/0.1.0.vendor.json?
- Recommendation: a: yo creo el tag v0.1.0 y la release con gh tras tu ok, espero el CI de release.yml, bajo su artefacto y subo docs/releases/0.1.0.vendor.json en un commit; b: tú creas el tag y la release y yo solo preparo las notas
- Answer: a
- Answered: 2026-12-02

## Q-55
- Refs: P-d0qbrn
- Status: answered
- Asked: 2026-12-08
- Question: Petición P-d0qbrn de galivelop-shared-dealer: alta del namespace gvsd copiando sus 7 esquemas a gart. ¿a) aceptar solo el registro del namespace (los esquemas se quedan en shared-dealer), b) aceptar tal cual (copiar los esquemas a gart), c) rechazar?
- Recommendation: a) aceptar en forma reducida: solo la entrada gvsd (repo galivelop-shared-dealer) en gart/namespaces.json y su página; los esquemas se quedan en shared-dealer, que los publica él (DDD §3: cada consumidor es dueño de sus esquemas, invariante 12). Se responde en el Hilo. Coste: una tarea pequeña, un commit.
- Answer: a
- Answered: 2026-12-08

## Q-56
- Refs: gart-H8
- Status: answered
- Asked: 2026-12-08
- Question: ¿Cuándo se envían las Peticiones de gart-H8 (copiar gart en gimg, gvoice, oi y gve)? a) cuando gart-H7 esté cerrado en gdev; b) ya, con Espera hasta que se cierre gart-H7
- Recommendation: a) después de cerrar gart-H7: lo que aprenda gdev cambia el encargo, y gvoice está atado a gart-H18
- Answer: a
- Answered: 2026-12-08

## Q-57
- Refs: gart-H18
- Status: answered
- Asked: 2026-12-08
- Question: gvoice usa exclusiveMinimum en 6 sitios de su main (common.schema.json y project-config.schema.json; exclusiveMaximum en ninguno). ¿a) gart admite exclusiveMinimum y exclusiveMaximum (gart-H18, test rojo sin el arreglo); b) se pide a gvoice por gvsd que no las use?
- Recommendation: a) admitirla en gart: gvoice la usa en 6 sitios con sentido (temperature y topP > 0), y prohibirla le obliga a cambiar el significado de sus esquemas
- Answer: a
- Answered: 2026-12-08

## Q-58
- Refs: P-1xkevx
- Status: answered
- Asked: 2026-12-08
- Question: P-1xkevx (galivelop-runtime): pide actualizar la descripción de grun y copiar a gart sus 8 esquemas. ¿a) aceptarla en forma reducida: nueva descripción de grun en gart/namespaces.json y docs/namespaces.md, los esquemas se quedan en runtime, y se les avisa en el Hilo de que Registry solo carga archivos *.schema.json (los suyos son grun.app.0.json…: tendrían que llamarse grun.app.0.schema.json); b) aceptarla entera, copiando los esquemas a gart; c) rechazarla?
- Recommendation: a) como P-d0qbrn (Q-55, inv. 12): gart no copia esquemas ajenos; cuesta una tarea pequeña (una línea de namespaces.json, su página y el test)
- Answer: a
- Answered: 2026-12-08

## Q-59
- Refs: gart-H20
- Status: answered
- Asked: 2026-12-08
- Question: Issue #10 de GitHub (galivelop-models): que los imports internos de gart sean relativos (from .canon import …) para poder copiarlo bajo otro paquete (gmod/_vendor/gart). ¿a) aceptarla como gart-H20 en v/0.2.0 y contestar en el issue al entregarla; b) rechazarla y que cada consumidor copie gart como paquete de primer nivel?
- Recommendation: a) sin imports relativos la copia solo puede ir como paquete gart de primer nivel y dos consumidores en el mismo entorno se pisan; cuesta una tarea pequeña: 32 imports en 8 módulos y un test que importe la copia bajo otro paquete
- Answer: a
- Answered: 2026-12-08
