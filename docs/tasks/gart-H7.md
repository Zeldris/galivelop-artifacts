# gart-H7: gdev, primer consumidor

**Estado:** encargo para una sesión en `galivelop-developer` (gdev); no se hace desde este repo · **Plan:** DDD §7 (fila gart-H7) y «gdev como consumidor» · **Depende de:** gart-H2, gart-H11 y el tag `v0.1.0`

## Objetivo

`gdev/schema.py` deja de tener su propio validador y pasa a ser la copia de solo lectura de `gart/`, con su
`VENDOR.json`. `gdev/schemas/` se queda en gdev. Hecho cuando el check de gdev está en verde.

## Pasos (en gdev, rama `claude/<tema>` hacia su rama de versión)

1. **Entrada de la persona:** el tag `v0.1.0` de este repo y `docs/releases/0.1.0.vendor.json`. Sin ellos, la copia
   se hace de `main` y se apunta como «versión sin tag».
2. **Campos volátiles a `meta`:** los 2 esquemas de gdev que los tienen (entre ellos `gdev.intervention/0`) los
   mueven a `meta`, en un `/0`, para que no entren en el hash. Un `/1` estable de GVE con esos campos pediría su `/2`.
3. **Copia:** desde este repo, `python3 -m gart vendor <ruta-de-gdev> --owner gdev --schemas <ruta-de-gdev>/gdev/schemas`
   no sirve para el paquete; el paquete va con `python3 -m gart vendor <ruta-de-gdev>` (copia a `<gdev>/gart/`) y
   los esquemas propios se validan con `Registry(carpeta, owner="gdev")`. Con `--update` si la carpeta existe.
4. **Test de la plantilla:** `python3 -m gart vendor <ruta-de-gdev> --test <gdev>/tests/test_vendor.py --copy gart`
   (no importa gart; comprueba la copia contra su `VENDOR.json`).
5. **`gdev/schema.py`:** reexporta lo que usa gdev desde `gart` y se borra el validador propio. Los tests de gdev
   que cubrían el validador pasan contra la copia (los de `tests/copies/test_gdev.py` de este repo son su referencia).
6. **No entra:** pasar los sha256 propios de gdev (`ddd`, `catalog_confirm`, `download`) a `content_hash`/`file_hash`:
   tarea aparte y medida, después de gart-H8.

## Comprobar

- El check de gdev en verde y `python3 -m gart vendor --check <gdev>/gart` sin diferencias.
- `tests/copies/test_gdev.py` de este repo, ahora con el clon de gdev disponible (estaba saltado).
- Al acabar, apuntar en la bitácora de este repo el commit de gdev y que H7 está cerrado.
