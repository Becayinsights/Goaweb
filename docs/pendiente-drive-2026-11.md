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

## 2 · Quince vídeos de cabecera

Pesan entre 43 y 148 MB cada uno, así que **los `.mov` no se suben al repo**.
Se descargan del Drive, se dejan en una carpeta y:

    python3 herramientas/preparar_videos.py <carpeta con los .mov>

Eso deja en `assets/video/` un `<slug>.mp4` de 3 a 8 MB y su `<slug>.jpg` de
portada, con el nombre del tratamiento al que pertenece cada uno. Después,
`python3 build.py` y commit. La ficha los pinta en el hueco de la foto, con
controles y sin descargar un byte hasta que alguien le da al play.

**Uno no casa con ningún tratamiento**: `video-principal-tratamientos-
protocoloderegeneracioncapilar`. En el catálogo no hay un tratamiento con ese
nombre —el doctor usa «Protocolo de regeneración capilar» para el apartado de
casos del capilar—, y en medicina capilar están «Mesoterapia capilar» y
«Tratamiento médico de la alopecia». Hay que preguntarle a cuál pertenece, o si
quiere una landing nueva con ese nombre. Mientras no se decida, ese vídeo no se
sube; los otros catorce sí.

## 3 · Dos cosas que decide el doctor

- **Falta una reseña.** Su lista del 17.09 nombra trece y en la web hay doce. La
  que no está es la segunda de mentón, «Cristina». Y de las dos de
  rinomodelación y las dos de mentón de su lista, el reparto de nombres se ha
  hecho por el orden en que aparecen (Nuria la primera, Laura la segunda;
  Carlota la de mentón que hay): conviene que lo confirme.
- **Anti arrugas se queda con seis fotografías** y no con tres, porque él mismo
  escribió que están bien: son dos pacientes × frente, entrecejo y patas de
  gallo. El resto de los tratamientos cumple el tope de tres.
