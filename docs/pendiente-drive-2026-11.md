# Lo que falta del Drive del doctor (carpeta «Cambios pag web GOA y archivos adjuntos»)

Todo lo que era código de los dos PDF del 5 de noviembre está hecho y publicado.
Lo que queda son **ficheros**: la red de la sesión no llega a Drive, y las fotos
clínicas no se hacen públicas para sortearlo. Así que los trae alguien a mano.

## 1 · Seis fotografías de antes y después

Tres casos nuevos: armonización facial, reposicionamiento de pómulo y bruxismo.
En el Drive se llaman `foto-<tratamiento>-antes/despues-antes` y `…-despues`.

Van a `assets/casos/` con **estos nombres exactos**, en WebP:

| Drive | Fichero en el repo |
|---|---|
| foto-armonizacionfacial-…-antes | `armonizacion-1-antes.webp` |
| foto-armonizacionfacial-…-despues | `armonizacion-1-despues.webp` |
| foto-reposicionamientopomulo-…-antes | `pomulo-1-antes.webp` |
| foto-reposicionamientopomulo-…-despues | `pomulo-1-despues.webp` |
| foto-bruxismo-…-antes | `bruxismo-1-antes.webp` |
| foto-bruxismo-…-despues | `bruxismo-1-despues.webp` |

Con los PNG originales en una carpeta, `herramientas/importar_casos.py` los
pasa a WebP de 750 px y les pone el nombre; hay que añadirle las tres áreas
nuevas a su tabla `AREAS` (hoy conoce capilar, labios, mandíbula, mentón,
anti arrugas, ojeras y rino).

Los tres casos ya están en `content/casos.json` apuntando a su landing, así que
en cuanto existan los ficheros aparecen solos en la galería, en su filtro y en
la ficha del tratamiento. Mientras no existan, no se enseña un hueco: el build
solo publica los casos que tienen las dos fotos.

## 2 · Quince vídeos de cabecera — HECHO (19.12.2026)

Los quince están en `assets/video/` (H.264 720p + póster JPG, 1,5–2,7 MB cada
uno) y en su ficha. El de «protocoloderegeneracioncapilar» va a la landing
`protocolo-regeneracion-capilar`, que ya existe. Los originales venían en HDR
(HLG) del iPhone: `herramientas/preparar_videos.py` ahora los pasa a SDR para
que no se vean lavados, y acepta un CRF como segundo argumento. Como son
verticales, la caja de la ficha toma forma 9:16 cuando hay vídeo.

## 3 · Dos cosas que decide el doctor

- **Falta una reseña.** Su lista del 17.09 nombra trece y en la web hay doce. La
  que no está es la segunda de mentón, «Cristina». Y de las dos de
  rinomodelación y las dos de mentón de su lista, el reparto de nombres se ha
  hecho por el orden en que aparecen (Nuria la primera, Laura la segunda;
  Carlota la de mentón que hay): conviene que lo confirme.
- **Anti arrugas se queda con seis fotografías** y no con tres, porque él mismo
  escribió que están bien: son dos pacientes × frente, entrecejo y patas de
  gallo. El resto de los tratamientos cumple el tope de tres.
