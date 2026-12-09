# GOΛ Medical Aesthetics — web

Web pública del Dr. Bengoa: medicina estética, medicina capilar y cirugía capilar.
Proyecto independiente. **No comparte código, datos ni despliegue con Becay Rentabilidad.**

## Estado

| Fase | Estado |
|---|---|
| Diseño (home + fichas) | v23 publicada para revisión |
| Contenido real (fotos, testimonios, datos de contacto) | pendiente del cliente |
| Implementación Next.js | no empezada |
| Área privada (fichas médicas, usuarios) | fuera de alcance en esta fase |

## Sistema visual

Es el lenguaje de iOS sobre la marca de GOA (pasada del 09.12.2026). Tres reglas
explican todo lo demás, y están escritas también al principio de
`design/goa-home.html`, que es donde vive el sistema entero:

1. **Superficies.** Fondo agrupado de hueso cálido (`--bg`) y, encima, tarjetas
   blancas. Lo que se toca o se compara —listas de tratamientos, reseñas,
   preguntas, datos de una ficha— vive en una tarjeta; lo que solo se lee va
   directo sobre el fondo. La única tarjeta en tinta es la que pide la cita.
2. **Dos letras.** Instrument Serif dibuja los titulares y nada más. Todo lo
   demás va en la sans del sistema: San Francisco en un iPhone o un Mac, Inter
   en el resto (en Apple, Inter ni se descarga). No hay monoespaciada ni
   mayúsculas con tracking.
3. **Lo que flota es cristal.** La isla de arriba, la barra de pestañas de
   abajo y el desplegable de tratamientos. Nada más lleva desenfoque ni sombra.

Un solo tema, el claro. Ningún color literal fuera del bloque de tokens.

**Vetado** (Luis, 09.12.2026): las cajas de aviso con una barra de color a la
izquierda. Un aviso es una línea de texto pequeño (`.note`), sin caja.

Piezas que se repiten, para no reinventarlas:

| Pieza | Clase | Dónde |
|---|---|---|
| Tarjeta agrupada con filas y filete | `.group` + `.tlist` / `.faq` / `.principles` / `.ficha` | índice, FAQ, sobre mí, ficha |
| Tira que se desliza con imán | `.quotes`, `.cases` (en móvil) | reseñas, antes y después |
| Hoja (`<dialog>`) | `.hoja` | ampliar un caso, leer una reseña entera |
| Control segmentado | `.seg` | antes / después dentro de la hoja, en móvil |
| Barra de pestañas | `.dock` > `.tabs` | móvil y tableta |
| Cinta de datos | `.rasgos` | ficha de tratamiento |

Cortes: **900 px** separa escritorio de compacto (la navegación baja a la barra
de pestañas; el mismo 900 está en el JS como `COMPACTO`), **700 px** es móvil
(tiras, hoja desde abajo) y **1280 px** es donde el índice cabe en tres columnas.

## Maqueta alojada (la que se envía al cliente)

**https://goa-bengoa.vercel.app** — Vercel, equipo BECAY, proyecto `goa-bengoa`,
conectado a este repositorio: cada push a `main` publica `site/`. Sin protección SSO,
para que se pueda abrir sin cuenta.

El enlace anterior, `goa-maqueta-becay.vercel.app`, sigue vivo como redirección 307
que conserva la ruta: lo que ya se compartió no se queda muerto. Ver `deploy/README.md`.

`site/` lo genera `build.py`: la home desde `design/goa-home.html` y las fichas desde
`content/tratamientos.json`. El `<style>` de la maqueta se publica como `/goa.css` (sin
comentarios) y su `<script>` como `/goa.js`; los cargan todas las páginas, así que el
sistema visual y el comportamiento tienen una sola fuente. Vercel no ejecuta el build:
publica `site/` tal cual, y por eso `site/` va en el repositorio.

Lleva `noindex, nofollow`: es una maqueta, no debe indexarse como la web del doctor.

Para actualizarla:

    python3 build.py
    git add -A && git commit && git push

## Maquetas en artifact (histórico de revisiones)

- Home, enlace de trabajo (se actualiza en cada versión): https://claude.ai/code/artifact/c712173e-2492-44ea-a81a-39d80f49a903
- Home v11, enlace limpio para enviar al cliente: https://claude.ai/code/artifact/3630d750-ac82-4f8f-b228-accdf8dcfb5a
  (enviadas antes: v9 `4b7968b8`, v10 `ea07fafa` — ambas con el fallo de pintado en iOS)

WhatsApp y las redes cachean la vista previa por URL: para enviar una versión nueva a alguien que
ya recibió el enlace, se publica una copia con otro nombre de fichero (`design/goa-home-vN.html`),
que genera una URL nueva. El enlace de trabajo se sigue actualizando en el mismo sitio.
- Sistema visual (v1, pendiente de actualizar a la paleta v2): https://claude.ai/code/artifact/6a9c460d-0b21-4a93-88a0-55312eacb5a3

Los dos ficheros fuente están en `design/`. Se abren en cualquier navegador sin build.

## Decisiones tomadas

**Stack previsto**: Next.js (App Router) + React, JavaScript, CSS con variables — sin framework de
estilos. El sistema visual está escrito ya como CSS de producción, así que la maqueta se porta
sin reescribir. Despliegue en Vercel.

**Identidad (v2)**: hueso mineral `#EFEEE8`, negro petróleo `#12201F` y verde quirófano `#1F5A4E`.
Se descarta el crema con dorado del logo original: es el uniforme de casi toda la medicina estética
y escora a femenino cuando media consulta es cirugía capilar masculina.
Tipografía: Instrument Serif para titulares y la sans del sistema para todo lo demás (ver
«Sistema visual»; Instrument Sans e IBM Plex Mono se retiraron el 09.12.2026).

**Marca (propuesta)**: dos piezas y un solo dibujo, ambas en SVG (`<symbol>` reutilizado).
- **Isologo** — la A dentro del círculo. Avatar, favicon, sello, bordado. Única pieza con círculo.
- **Logo** — solo el nombre, `GOΛ`, sin círculo, con esa misma A como tercera letra.
La A tiene asta fina y asta gruesa cortadas en horizontal, como la de una serif de alto contraste,
para que junto a la G y la O se lea como letra y no como icono pegado.
El logo original (texto muy fino y muy espaciado) se descarta porque se rompe en favicon y avatar.

**Contenido**: todo el copy sale del esquema del cliente. Donde no hay material real —fotografía
clínica, testimonios, teléfono— hay un hueco tramado y etiquetado, nunca contenido inventado.

## Estructura de la web

```
/                         Inicio
/sobre-mi                 Sobre mí
/medicina-estetica        Área + 6 tratamientos
/medicina-capilar         Área + 4 tratamientos
/cirugia-capilar          Área + 5 tratamientos
/antes-y-despues          Galería con filtros
/opiniones                Testimonios
/faq                      Preguntas frecuentes
/contacto                 Reserva de cita
/aviso-legal /privacidad /cookies
```

15 fichas de tratamiento, todas con la misma plantilla: qué es · para quién está indicado ·
cómo se realiza · beneficios · duración y recuperación · resultados · FAQ · CTA.

## SEO y búsqueda agéntica

Ver `docs/seo.md`.

## Pendiente del cliente

- Fotografía clínica de antes y después, con consentimiento firmado por paciente
- Retrato del doctor y fotos de consulta
- Testimonios reales (texto o vídeo) con autorización
- Teléfono, WhatsApp, dirección y sistema de reserva de cita
- Número de registro sanitario del centro (obligatorio en publicidad sanitaria)
- Dominio definitivo
- Decisión sobre la marca: se aprueba el símbolo nuevo o se mantiene el logo actual

## Notas para la implementación

- La barra fija de contacto del móvil se retiró de la maqueta: dentro del iframe del
  visor de artifacts en iOS flotaba sobre el contenido. En el sitio propio, con dominio
  y sin iframe, se puede recuperar.
- Nada de `100vw` para bloques a sangre: la sección va a ancho completo con su
  contenedor dentro. `100vw` obliga a recortar el eje horizontal y eso rompe el
  `position:sticky` de la cabecera.
- Nada de `overflow-x:clip` en `html` ni en `body`: no hace falta (comprobado a
  360, 390, 430, 768 y 1280) y rompe el sticky en iOS.
- `backdrop-filter`: en las maquetas v9 y v10, vistas dentro del iframe del visor
  de artifacts, iOS Safari dejaba de pintar a partir de cierto punto y el resto
  salía en blanco; entonces se quitó el desenfoque en móvil. Desde el 09.12.2026
  vuelve a estar en todos los anchos, solo en tres piezas pequeñas y fijas (isla,
  barra de pestañas, desplegable) y en el velo de la hoja: la web ya no vive en
  un iframe —que iOS estira al alto del documento entero— y el documento mide la
  mitad. **No se ha podido probar en un iPhone desde el entorno de desarrollo.**
  Si reaparece, el interruptor está en `design/goa-home.html`, junto al bloque
  del cristal: la regla de `prefers-reduced-transparency` deja las tres piezas
  opacas; basta con sacarla de su media query.
- `mask-image` sobre bloques grandes, no. Las flechas son máscaras, pero de
  7 × 12 px; el fundido de la tira de reseñas solo se aplica con ratón.
- Lo que escucha el scroll (isla, sección activa, puntos del carrusel) se ejecuta
  una vez por fotograma (`requestAnimationFrame`), no en cada evento.
