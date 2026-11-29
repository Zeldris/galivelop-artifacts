# ¿Entran en gart las palabras clave que usan gimg y gvoice fuera del §6?

Status: accepted

Sí: `allOf`, `if`/`then`/`else`, `maxProperties` y `dependentRequired` entran en el subconjunto (Q-18, gart-H3).
`oneOf`, `anyOf`, `not` y `format` siguen fuera.

Por qué: gimg usa `maxProperties` y `dependentRequired`, y gvoice `allOf` e `if`/`then`/`else`, en sus esquemas
reales; sin ellas no pasan a gart en gart-H8, y la regla «gana la más estricta» (inv. 8) no se aplica a lo que gart no
valida. Coste: cuatro palabras clave más que mantener y traducir en el catálogo (gart-H6).

Descartado: que gimg y gvoice reescriban esos esquemas y lleven las comprobaciones a su código, como hizo gdev con
`oneOf`; y aplazar la decisión a gart-H8.

Sección de origen: 6. Alcance
