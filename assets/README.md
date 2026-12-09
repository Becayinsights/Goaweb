# Imágenes

Dos ficheros, reconocidos por el nombre. `build.py` los reduce y los prepara al
generar el sitio; no hace falta tocarlos antes de subirlos.

| Fichero | Dónde sale | Qué se hace con él |
|---|---|---|
| `hero.*` (o, si no existe, `cierre.*`) | La fotografía del hero | Se recorta en vertical 4:5 y se guarda nítida a 1100 px. |
| `retrato.*` | Sobre mí | Se reduce a 900 px de ancho, en vertical 3:4. Mientras no exista, la sección pasa a una columna, sin hueco. |

Formatos: `.jpg`, `.jpeg`, `.png` o `.webp`. Sube el original tal cual, sin
recortar ni comprimir: de eso se encarga el build.

## Antes y después

Sube las parejas tal cual, con el nombre que les pone la clínica, aquí o en la
raíz del repositorio:

    fotos-Antesydespues-<área>-antes<n>.png
    fotos-Antesydespues-<área>-despues<n>.png

Y ejecuta:

    python3 herramientas/importar_casos.py
    python3 build.py

El importador las recodifica a WebP, las coloca en `assets/casos/` y las añade
a `content/casos.json` con su número de caso y su tratamiento. Los originales se
borran: pesan veinte veces más y git ya guarda una copia.

Un número con punto —`4.1` y `4.2`— son dos vistas del mismo paciente y
comparten número de caso. Una pareja incompleta no se importa: un antes sin
después no es un caso.

Las áreas reconocidas están en `AREAS`, dentro del propio script. Para una
nueva, se añade ahí una línea.
