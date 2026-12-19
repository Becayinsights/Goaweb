#!/usr/bin/env python3
"""Genera el sitio estático de site/ a partir de la maqueta y del contenido.

    python3 build.py

- design/goa-home.html es la fuente de la home y de TODO el sistema visual:
  su <style> se publica como /goa.css y su <script> como /goa.js, y los dos
  se cargan en todas las páginas. Lo que se cambie ahí, cambia en todas.
- content/tratamientos.json alimenta el índice, los precios y las fichas.
- content/casos.json y content/testimonios.json, los antes y después y las
  reseñas.
- Las fichas son una sola plantilla, tratamiento.html, que resuelve el
  tratamiento por la ruta. vercel.json reescribe /tratamientos/<slug> hacia
  ella, así que las URLs son las definitivas desde ya.

Vercel no ejecuta este script: publica site/ tal cual. Después de tocar algo
hay que volver a generar y subir site/ con el resto.
"""
import json, html, os, pathlib, re

RAIZ = pathlib.Path(__file__).parent
SITE = RAIZ / "site"
E = html.escape

# A dónde lleva "Reservar cita". Vive en el proyecto de la clínica, que es donde
# está la agenda; se pasa por entorno para poder apuntar a la URL definitiva sin
# tocar el código:  RESERVAS=https://citas.dominio.es/reservar python3 build.py
RESERVAS = os.environ.get("RESERVAS", "https://goa-citas-becay.vercel.app/reservar")

# Lo que se ve al compartir el enlace. Sigue con noindex hasta que sea la web
# definitiva, pero el texto ya es el del doctor, no el de una maqueta.
DESC = ("Dr. Manuel Bengoa. Medicina estetica, medicina capilar y cirugia capilar "
        "con enfoque medico y resultados naturales.")
# Lo que se lee sobre el retrato de «Sobre mí». El nombre es el de DESC y el
# cargo, el que el doctor se da en su propio texto.
DOCTOR = ("Dr. Manuel Bengoa", "Médico estético y cirujano capilar")
# Fondo de la página (--bg de la maqueta): la barra del navegador en móvil.
COLOR_FONDO = "#F3F1EC"
# El icono de la pestaña: la A sobre un cuadrado de tinta, que se ve igual en
# una barra clara que en una oscura. (El anterior era la A en hueso sobre
# transparente y en una pestaña clara no se veía.)
ICON = ('<link rel="icon" href="data:image/svg+xml,<svg xmlns=%27http://www.w3.org/2000/svg%27 '
        'viewBox=%270 0 100 100%27><rect width=%27100%27 height=%27100%27 rx=%2723%27 fill=%27%230C1413%27/>'
        '<g transform=%27translate(50 50) scale(.6) translate(-50 -49)%27 fill=%27%23F3F1EC%27>'
        '<path d=%27M48 18 L52 18 L28 80 L22 80 Z%27/><path d=%27M46 18 L54 18 L78 80 L66 80 Z%27/>'
        '</g></svg>">')
# Solo dos familias: la serif de los titulares y, para quien no tiene San
# Francisco (Android, Windows), Inter. En un iPhone o un Mac la sans es la del
# sistema y esta segunda ni se descarga.
FUENTES = ('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
           'family=Instrument+Serif:ital@0;1&family=Inter:wght@400..700&display=swap">')
# Lo que main() añade a la cabecera de todas las páginas (el icono de iOS, si
# se ha podido generar).
EXTRA_CABEZA = ""


def fondo():
    """La fotografía del hero: nítida, en vertical 4:5 y a 1100 px de ancho.

    Sale de assets/hero.* si existe y, si no, de assets/cierre.*. Antes esta
    función la guardaba desenfocada para usarla de fondo; ahora el hero es
    papel liso con la foto a la vista. El recorte se ancla a la derecha, que en
    la foto actual es donde está la fachada: centrado, medio marco sería cielo.
    """
    fotos = [f for patron in ("hero.*", "cierre.*") for f in sorted((RAIZ / "assets").glob(patron))
             if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    viejo = SITE / "cierre.jpg"
    if viejo.exists():
        viejo.unlink()               # la versión desenfocada ya no se publica
    if not fotos:
        return "\n.hero-img{display:none}\n.hero-in{grid-template-columns:1fr}\n"
    foto, destino = fotos[0], SITE / "hero.jpg"
    from PIL import Image
    im = Image.open(foto).convert("RGB")
    ancho = min(im.width, round(im.height * 4 / 5))
    alto = round(ancho * 5 / 4)
    izq = im.width - ancho if foto.stem == "cierre" else (im.width - ancho) // 2
    arriba = (im.height - alto) // 2
    im = im.crop((izq, arriba, izq + ancho, arriba + alto)).resize((1100, 1375), Image.LANCZOS)
    im.save(destino, quality=72, optimize=True, progressive=True)
    print(f"{'foto del hero':20} {foto.name} -> {destino.stat().st_size:>7,} bytes")
    return ""


def retrato():
    """El retrato del doctor para «Sobre mí». Devuelve si hay retrato.

    Basta con dejar en assets/ una imagen que se llame retrato.* y aparece sola;
    si no está, la sección se queda sin columna de foto. Se guarda a 900 px de
    ancho en vertical 3:4: más resolución no se ve en pantalla y sí se paga al
    cargar.
    """
    fotos = [f for f in (RAIZ / "assets").glob("retrato.*")
             if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    if not fotos:
        return False
    foto, destino = fotos[0], SITE / "retrato.jpg"
    try:
        from PIL import Image
        im = Image.open(foto).convert("RGB")
        alto = round(im.width * 4 / 3)
        if im.height > alto:
            # Anclado arriba y no al centro: en un retrato la cabeza está en la
            # mitad de arriba, y centrar el recorte le corta la frente.
            arriba = round(im.height * 0.045)
            im = im.crop((0, arriba, im.width, min(arriba + alto, im.height)))
        ancho = 900
        if im.width > ancho:
            im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
        im.save(destino, quality=82, optimize=True, progressive=True)
        print(f"{'retrato':20} {foto.name} -> {destino.stat().st_size:>7,} bytes")
    except ImportError:
        destino.write_bytes(foto.read_bytes())
    return True


def icono_ios():
    """El icono que usa iOS al añadir la web a la pantalla de inicio: la A de
    la marca sobre tinta, a 180 px. iOS le pone él mismo las esquinas."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return ""
    lado = 180 * 4                     # se dibuja a 4x y se reduce: bordes limpios
    im = Image.new("RGB", (lado, lado), "#0C1413")
    lapiz = ImageDraw.Draw(im)
    k = 0.58 * lado / 100              # la A ocupa el 58 % del icono
    punto = lambda x, y: (lado / 2 + (x - 50) * k, lado / 2 + (y - 49) * k)
    for asta in ([(48, 18), (52, 18), (28, 80), (22, 80)], [(46, 18), (54, 18), (78, 80), (66, 80)]):
        lapiz.polygon([punto(x, y) for x, y in asta], fill=COLOR_FONDO)
    im.resize((180, 180), Image.LANCZOS).save(SITE / "apple-touch-icon.png", optimize=True)
    return '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'


def cargar():
    d = json.loads((RAIZ / "content" / "tratamientos.json").read_text(encoding="utf-8"))
    todos = [(a, t) for a in d["areas"] for t in a["tratamientos"]]
    return d, todos


def partir_home():
    """Devuelve (css, cuerpo, js) de la maqueta de diseño.

    El <script> de la maqueta sale del cuerpo: se publica aparte, como /goa.js,
    y lo cargan todas las páginas desde la cabecera."""
    src = (RAIZ / "design" / "goa-home.html").read_text(encoding="utf-8")
    css = src[src.index("<style>") + len("<style>"): src.index("</style>")]
    cuerpo = src[src.index("</style>") + len("</style>"):]
    ini, fin = cuerpo.rindex("<script>"), cuerpo.rindex("</script>")
    js = cuerpo[ini + len("<script>"):fin].strip() + "\n"
    cuerpo = cuerpo[:ini] + cuerpo[fin + len("</script>"):]
    return css, cuerpo, js


def limpiar_css(css):
    """Quita los comentarios de la hoja publicada. En la maqueta explican el
    porqué de cada bloque y son la mitad del fichero; al visitante no le sirven
    y la hoja bloquea el primer pintado de todas las páginas."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return re.sub(r"\n\s*\n+", "\n", css).strip() + "\n"


def cabeza(titulo, descripcion):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="{E(descripcion)}">
<meta name="theme-color" content="{COLOR_FONDO}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="GOA Medical Aesthetics">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(descripcion)}">
<meta name="twitter:card" content="summary">
{ICON}
{EXTRA_CABEZA}<title>{E(titulo)}</title>
{FUENTES}
<link rel="stylesheet" href="/goa.css">
<script src="/goa.js" defer></script>
</head>
<body>"""


# Las secciones, en el orden en que aparecen al bajar: (ancla, icono, nombre).
# Tratamientos no está en la lista: no es un salto a una sección sino un
# desplegable, y por eso es lo único que en móvil se queda arriba, en la isla.
# La misma lista está escrita en la maqueta (isla y barra de pestañas de la
# home); si cambia aquí, cambia allí.
PESTANAS = [("resultados", "i-ba", "Antes y después"), ("testimonios", "i-rev", "Reseñas"),
            ("sobre-mi", "i-doc", "Sobre mí"), ("faq", "i-faq", "FAQ")]


def isla():
    """La cabecera de las páginas que no son la home (la de la home está en la
    maqueta, con anclas en vez de rutas)."""
    enlaces = "\n".join(f'      <a href="/#{ancla}">{nombre}</a>' for ancla, _, nombre in PESTANAS)
    return f"""<div class="hbar">
  <header class="island intro" id="island">
    <a class="mark" href="/" aria-label="GOA Medical Aesthetics — inicio">
      <span class="mark-w"><span class="mark-go">GO</span><span class="mark-fill"><svg class="mark-a" aria-hidden="true"><use href="#goa-a"/></svg></span></span>
      <span class="mark-sub">Medical Aesthetics<br>Dr. Bengoa</span>
    </a>
    <nav class="nav" id="nav" aria-label="Secciones de la página">
      <button class="drop" type="button" aria-expanded="false" aria-controls="mega">Tratamientos</button>
{enlaces}
    </nav>
    <a class="btn btn-solid btn-sm cta-top" href="/#contacto"><span class="cta-larga">Pedir valoración</span><span class="cta-corta">Valoración</span></a>
  </header>
</div>"""


def dock():
    """La barra de pestañas de móvil: las mismas secciones, con su icono."""
    pestanas = "\n".join(
        f'    <a href="/#{ancla}"><svg class="ico" aria-hidden="true"><use href="#{icono}"/></svg>'
        f'<span>{nombre}</span></a>' for ancla, icono, nombre in PESTANAS)
    return f"""<nav class="dock" id="dock" aria-label="Secciones de la página">
  <div class="tabs" id="navd">
{pestanas}
  </div>
</nav>"""


def mega(d):
    """El desplegable del header, con la misma lista que la sección."""
    return f"""<div class="mega" id="mega" hidden>
  <div class="mega-in">
    <div class="index">
{indice(d)}
    </div>
    <a class="mega-todos" href="/#tratamientos">Ver todos los tratamientos y precios</a>
  </div>
</div>"""


def trozo(cuerpo, ini, fin):
    """Una pieza de la maqueta, de `ini` a `fin` inclusive, para repetirla tal
    cual en las demás páginas. Falla si la maqueta ya no la tiene."""
    a = cuerpo.index(ini)
    return cuerpo[a: cuerpo.index(fin, a) + len(fin)]


def sprite(cuerpo):
    """Los símbolos SVG (marca e iconos)."""
    return trozo(cuerpo, '<svg aria-hidden="true" style="position:absolute', "</svg>")


def hoja(cuerpo):
    """La hoja para ampliar un caso o leer una reseña entera."""
    return trozo(cuerpo, '<dialog class="hoja"', "</dialog>")


def pie(raiz="/"):
    """El pie de todas las páginas. En la home `raiz` va vacía, para que
    «Tratamientos» sea un ancla y no una recarga."""
    return f"""<footer class="shell foot">
  <div class="foot-in">
    <div>
      <span class="mark" style="pointer-events:none">
        <span class="mark-w">GO<svg class="mark-a" aria-hidden="true"><use href="#goa-a"/></svg></span>
      </span>
      <p class="foot-sub">Medicina estética · Medicina capilar · Cirugía capilar<br>by Dr. Bengoa</p>
    </div>
    <nav class="foot-links" aria-label="Enlaces legales">
      <a href="{raiz}#tratamientos">Tratamientos</a>
      <a href="/aviso-legal">Aviso legal</a>
      <a href="/privacidad">Política de privacidad</a>
      <a href="/cookies">Política de cookies</a>
      <a href="/consentimientos">Consentimientos informados</a>
    </nav>
  </div>
</footer>"""


def indice(d):
    """El índice de tratamientos con su precio: una sola lista para la sección
    y para el desplegable. Cada área es un título y una tarjeta de filas."""
    cols = []
    for a in d["areas"]:
        filas = "\n".join(
            f'              <li><a href="/tratamientos/{t["slug"]}"><span class="t-n">{E(t["nombre"])}</span>'
            f'<span class="tprice">{E(t["precio_corto"])}</span></a></li>'
            for t in a["tratamientos"])
        cols.append(f'''        <div class="tgroup">
          <h3 class="g-title">{E(a["nombre"])}</h3>
          <div class="group">
            <ul class="tlist">
{filas}
            </ul>
          </div>
        </div>''')
    return "\n".join(cols)


def perfiles():
    """Cada reseña es una tarjeta: quién la firma, de qué tratamiento y el texto.

    Nombre, tratamiento y foto salen del JSON. Son mensajes reales de pacientes
    y no se inventa quién los firma: sin nombre queda en «Paciente» y, sin
    foto, el círculo lleva la inicial (o la marca, si tampoco hay nombre).
    """
    fichas = []
    for t in json.loads((RAIZ / "content" / "testimonios.json").read_text(encoding="utf-8")):
        nombre = (t.get("nombre") or "").strip()
        if t.get("foto"):
            circulo = f'<img src="{E(t["foto"])}" alt="" width="40" height="40">'
        elif nombre:
            circulo = E(nombre[:1].upper())
        else:
            circulo = '<svg aria-hidden="true"><use href="#goa-a"/></svg>'
        sub = f'<span class="perfil-t">{E(t["tratamiento"])}</span>' if t.get("tratamiento") else ""
        fichas.append(f'''    <figure class="quote">
      <figcaption class="quote-perfil">
        <span class="avatar" aria-hidden="true">{circulo}</span>
        <span class="perfil"><span class="perfil-n">{E(nombre or "Paciente")}</span>{sub}</span>
      </figcaption>
      <blockquote class="quote-body">{E(t["texto"])}</blockquote>
    </figure>''')
    return "\n".join(fichas)


def casos():
    """Los casos con fotografía. Solo salen los que tienen las dos imágenes: un
    antes sin después no es un caso, y un hueco vacío al lado de fotos reales
    hace que toda la sección parezca a medio hacer."""
    fichero = RAIZ / "content" / "casos.json"
    if not fichero.exists():
        return []
    fuera = []
    for c in json.loads(fichero.read_text(encoding="utf-8")).get("casos", []):
        par = [(RAIZ / "assets" / "casos" / f'{c["id"]}-{lado}.webp') for lado in ("antes", "despues")]
        if all(f.exists() for f in par):
            fuera.append(c)
    return fuera


# El nombre que se lee en el filtro y en la cabecera de la foto ampliada.
NOMBRES_CAT = {"capilar": "Protocolo de regeneración capilar", "labios": "Labios",
               "ojeras": "Ojeras", "rino": "Rinomodelación", "armonizacion": "Armonización facial",
               "mandibula": "Marcación mandibular", "menton": "Mentón", "pomulo": "Pómulo",
               "antiarrugas": "Anti arrugas", "bruxismo": "Bruxismo"}


def figura(c):
    """Una pareja de antes y después. Es un botón: al tocarla se abre grande
    (lo hace goa.js). Las imágenes van con loading=lazy porque están lejos del
    principio y no deben retrasar lo que se ve al entrar.

    Si se cambia este marcado, hay que cambiar también el que la ficha de
    tratamiento monta en JS (FICHA_JS, más abajo): son la misma pieza."""
    cats = c.get("cats", [])
    nombre = NOMBRES_CAT.get(cats[0], cats[0].title()) if cats else "Antes y después"
    pie = " · ".join(x for x in (c.get("tratamiento"), c.get("vista")) if x)
    foto = lambda lado, alt: (f'<img src="/casos/{c["id"]}-{lado}.webp" alt="{alt}" loading="lazy" '
                              'decoding="async" width="750" height="938">')
    return (
        f'    <figure class="case" data-cat="{" ".join(cats)}" data-t="{E(nombre)}">\n'
        f'      <button class="slot" type="button" aria-label="{E("Ampliar: " + ", ".join(x for x in (nombre, pie) if x))}">'
        f'{foto("antes", "Antes")}{foto("despues", "Después")}'
        '<span class="slot-lbl izq" aria-hidden="true">Antes</span>'
        '<span class="slot-lbl der" aria-hidden="true">Después</span>'
        '<svg class="ico slot-zoom" aria-hidden="true"><use href="#i-zoom"/></svg></button>\n'
        + (f'      <figcaption class="case-det">{E(pie)}</figcaption>\n' if pie else "")
        + '    </figure>')


def copiar_casos():
    """Las fotos ya vienen reducidas y en WebP desde assets/casos; aquí solo se
    copian. WebP porque en fotografía pesa en torno a la mitad que un JPEG de la
    misma calidad, y lo entiende cualquier navegador desde 2020."""
    origen, destino = RAIZ / "assets" / "casos", SITE / "casos"
    if not origen.exists():
        return
    destino.mkdir(exist_ok=True)
    n = 0
    vivos = set()
    for f in origen.glob("*.webp"):
        (destino / f.name).write_bytes(f.read_bytes())
        vivos.add(f.name)
        n += 1
    # Y se barre lo que ya no existe en assets: si no, una foto retirada o
    # recodificada se queda publicada para siempre en site/.
    for viejo in destino.iterdir():
        if viejo.name not in vivos:
            viejo.unlink()
    if n:
        print(f"{'casos':20} {n} fotografías")


def videos():
    """Los vídeos de las fichas: assets/video/<slug>.mp4, y <slug>.jpg de portada.

    Se copian tal cual, ya comprimidos (herramientas/preparar_videos.py); aquí no
    se recodifica nada porque un vídeo de la cámara del doctor pesa cien megas y
    eso no se sube a un repositorio ni se sirve a un móvil. Devuelve los slugs
    que tienen vídeo, que es lo que la ficha necesita saber.
    """
    origen, destino = RAIZ / "assets" / "video", SITE / "video"
    if not origen.exists():
        return {}
    destino.mkdir(exist_ok=True)
    hay, vivos = {}, set()
    for f in sorted(origen.iterdir()):
        if f.suffix.lower() not in (".mp4", ".jpg", ".jpeg", ".webp"):
            continue
        (destino / f.name).write_bytes(f.read_bytes())
        vivos.add(f.name)
        if f.suffix.lower() == ".mp4" and not f.stem.endswith(".hdr"):
            hay[f.stem] = {"mp4": f.name}
    for slug in hay:
        if (origen / f"{slug}.hdr.mp4").exists():     # el HDR original, para Safari
            hay[slug]["hdr"] = f"{slug}.hdr.mp4"
        for ext in (".jpg", ".jpeg", ".webp"):
            if (origen / (slug + ext)).exists():
                hay[slug]["poster"] = slug + ext
                break
    for viejo in destino.iterdir():      # lo retirado de assets deja de publicarse
        if viejo.name not in vivos:
            viejo.unlink()
    if hay:
        peso = sum((origen / v["mp4"]).stat().st_size for v in hay.values())
        print(f"{'vídeos':20} {len(hay)} fichas -> {peso:>10,} bytes")
    return hay


def galeria():
    """Todos los casos con fotografía, en el orden del JSON."""
    return "\n".join(figura(c) for c in casos())


def filtros():
    """Los filtros salen de los casos que hay, no de una lista escrita a mano:
    un filtro que no encuentra nada es una promesa incumplida."""
    hay = []
    for c in casos():
        for x in c.get("cats", []):
            if x not in hay:
                hay.append(x)
    if len(hay) < 2:
        return ""                    # con una sola categoría, filtrar no filtra nada
    # Y si dos categorías seleccionan exactamente los mismos casos, sobra una:
    # dos botones distintos que hacen lo mismo confunden más de lo que ayudan.
    vistos, limpio = [], []
    for x in hay:
        conjunto = {c["id"] for c in casos() if x in c.get("cats", [])}
        if conjunto in vistos:
            continue
        vistos.append(conjunto)
        limpio.append(x)
    if len(limpio) < 2:
        return ""
    botones = [f'    <button class="chip" type="button" data-f="{x}" '
               f'aria-pressed="{"true" if i == 0 else "false"}">{NOMBRES_CAT.get(x, x.title())}</button>'
               for i, x in enumerate(limpio)]
    return "\n".join(botones)


LEGALES = [
    ("aviso-legal", "Aviso legal"),
    ("privacidad", "Política de privacidad"),
    ("cookies", "Política de cookies"),
    ("consentimientos", "Consentimientos informados"),
]


def legal(slug, titulo, cuerpo, d):
    """Una página por documento legal. El texto lo redacta quien corresponda;
    la página existe desde ya para que ningún enlace del pie caiga en vacío."""
    return f"""{cabeza(titulo + " · GOA Medical Aesthetics", DESC)}

{sprite(cuerpo)}

{isla()}

{mega(d)}

<main id="top">
<section class="shell trat">
  <a class="back" href="/">Inicio</a>
  <h1>{E(titulo)}</h1>
  <p class="copy">Por completar.</p>
</section>
</main>

{pie()}

{dock()}

</body>
</html>
"""


# Lo que rellena la ficha de tratamiento. Va como texto llano con dos huecos
# (__DATOS__ y __CASOS__) y no como f-string: así las llaves del JS se
# escriben una sola vez.
FICHA_JS = r"""
(function(){
  "use strict";
  var DATOS = __DATOS__;
  var slug = decodeURIComponent(location.pathname.replace(/\/$/,"").split("/").pop() || "");
  if(!DATOS[slug]){
    var q = new URLSearchParams(location.search).get("t");
    if(q && DATOS[q]) slug = q;
  }
  var t = DATOS[slug];
  if(!t){ location.replace("/#tratamientos"); return; }

  function id(x){ return document.getElementById(x); }
  function crea(etiqueta, clase, texto){
    var n = document.createElement(etiqueta);
    if(clase) n.className = clase;
    if(texto != null) n.textContent = texto;
    return n;
  }

  document.title = t.nombre + " · GOA Medical Aesthetics";
  id("t-area").textContent = t.area;
  id("t-nombre").textContent = t.nombre;
  if(t.claim){
    var claim = id("t-claim");
    claim.textContent = t.claim; claim.hidden = false;
  }
  /* El texto puede venir como una frase o como varios párrafos: el doctor
     escribe las fichas nuevas en varios y partirlos aquí evita un muro. */
  var cuerpo = id("t-texto");
  [].concat(t.texto).forEach(function(parrafo){ cuerpo.appendChild(crea("p", "", parrafo)); });

  /* La cinta de datos. Lo que no se ha dicho no se inventa: sale una columna
     por cada dato que haya, y si no hay ninguno, no hay cinta. Cada par va en
     su caja (un div dentro de un dl es HTML válido justo para esto). */
  var RASGOS = [["resultado","Resultado"],["aplicacion","Aplicación"],
                ["duracion","Duración"],["anestesia","Anestesia"]];
  var rasgos = id("t-rasgos"), cinta = t.ficha || {}, hay = 0;
  RASGOS.forEach(function(par){
    if(!cinta[par[0]]) return;
    var caja = crea("div");
    caja.appendChild(crea("dt", "", par[1]));
    caja.appendChild(crea("dd", "", cinta[par[0]]));
    rasgos.appendChild(caja);
    hay++;
  });
  rasgos.hidden = !hay;

  /* El vídeo del tratamiento ocupa el hueco de la foto. Va con controles y
     preload="none": son vídeos de varios megas y descargarlos a todo el que
     entra, para que la mayoría no los vea, sale caro en un móvil. */
  if(t.video){
    var hueco = document.querySelector(".trat-foto");
    var v = document.createElement("video");
    v.controls = true; v.playsInline = true; v.preload = "none";
    v.setAttribute("playsinline","");
    if(t.video.poster) v.poster = "/video/" + t.video.poster;
    /* Si el navegador reproduce HEVC y la pantalla es HDR (Safari en casi
       cualquier iPhone, iPad o Mac), va el vídeo en su HDR original, como lo
       grabó el doctor; si no, el H.264 en SDR, que lo reproduce todo. */
    var src = document.createElement("source");
    var hdr = t.video.hdr && window.matchMedia &&
      matchMedia("(dynamic-range: high)").matches &&
      v.canPlayType('video/mp4; codecs="hvc1.2.4.L93.B0"');
    src.src = "/video/" + (hdr ? t.video.hdr : t.video.mp4); src.type = "video/mp4";
    v.appendChild(src);
    hueco.appendChild(v);
    hueco.classList.add("es-video");
  }

  /* La tarjeta de datos: el precio primero, que es lo que se busca. */
  var ficha = id("t-ficha");
  function fila(k, v, clase){
    var f = crea("div", "ficha-row" + (clase ? " " + clase : ""));
    f.appendChild(crea("span", "ficha-k", k));
    f.appendChild(crea("span", "ficha-v", v));
    ficha.appendChild(f);
  }
  /* Un precio que no es una cifra («A determinar según valoración») va en un
     cuerpo menor: a tamaño de cifra ocupaba tres líneas. */
  fila("Precio", t.precio, "ficha-precio" + (/\d/.test(t.precio) ? "" : " es-texto"));
  (t.datos || []).forEach(function(par){
    /* Si la cinta ya da la duración —es el dato más reciente del doctor—, no
       se repite debajo la anterior: en tres fichas eran dos cifras distintas
       en la misma página (p. ej. «10-12 meses» arriba y «6–12 meses» aquí).
       Para volver a enseñarla basta con quitar esta línea. */
    if(cinta.duracion && /^duraci[oó]n/i.test(par[0])) return;
    fila(par[0], par[1]);
  });

  /* Los casos de este tratamiento. Si no tiene ninguno, la sección entera se
     queda fuera: mejor no prometer un antes y después que no existe. El
     marcado es el mismo que genera figura() en build.py. */
  var CASOS = __CASOS__;
  var mios = Object.keys(CASOS).map(function(k){ return CASOS[k]; })
    .filter(function(c){ return (c.tratamientos || []).indexOf(slug) > -1; });
  if(mios.length){
    var cajaCasos = id("t-casos");
    mios.forEach(function(c){
      var f = crea("figure", "case"), b = crea("button", "slot");
      var pie = [c.tratamiento, c.vista].filter(Boolean).join(" · ");
      f.setAttribute("data-t", t.nombre);
      b.type = "button";
      b.setAttribute("aria-label", "Ampliar: " + [t.nombre, pie].filter(Boolean).join(", "));
      [["antes","Antes"],["despues","Después"]].forEach(function(par){
        var im = document.createElement("img");
        im.alt = par[1]; im.loading = "lazy"; im.decoding = "async"; im.width = 750; im.height = 938;
        im.src = "/casos/" + c.id + "-" + par[0] + ".webp";
        b.appendChild(im);
      });
      [["izq","Antes"],["der","Después"]].forEach(function(par){
        var e = crea("span", "slot-lbl " + par[0], par[1]);
        e.setAttribute("aria-hidden","true");
        b.appendChild(e);
      });
      b.insertAdjacentHTML("beforeend", '<svg class="ico slot-zoom" aria-hidden="true"><use href="#i-zoom"/></svg>');
      f.appendChild(b);
      if(pie) f.appendChild(crea("figcaption", "case-det", pie));
      cajaCasos.appendChild(f);
    });
    cajaCasos.setAttribute("data-n", mios.length);
    id("resultados-t").hidden = false;
  }

  /* Lo que va dentro del tratamiento y no se cobra aparte. */
  var inc = t.incluye || [];
  if(inc.length){
    var cajaInc = id("t-incluye");
    inc.forEach(function(x){
      var b = crea("div", "inc-b");
      b.appendChild(crea("h3", "", x.titulo));
      b.appendChild(crea("p", "", x.texto));
      cajaInc.appendChild(b);
    });
    id("incluye").hidden = false;
  }
})();
"""


def landing(d, todos, cuerpo):
    """Una plantilla para todas las fichas; la ruta decide cuál se pinta.

    El orden es el de la ficha de una app: nombre, la cinta de datos, la
    tarjeta con el precio y, después, el texto y los botones. En escritorio la
    tarjeta (y el vídeo, si lo hay) va en una columna a la derecha; en móvil
    sube justo debajo del nombre."""
    vids = videos()
    datos = {t["slug"]: {**t, "area": a["nombre"], "tag": a["tag"],
                         **({"video": vids[t["slug"]]} if t["slug"] in vids else {})}
             for a, t in todos}
    js = (FICHA_JS
          .replace("__DATOS__", json.dumps(datos, ensure_ascii=False))
          .replace("__CASOS__", json.dumps({c["id"]: c for c in casos()}, ensure_ascii=False)))
    return f"""{cabeza("Tratamiento · GOA Medical Aesthetics", DESC)}

{sprite(cuerpo)}

{isla()}

{mega(d)}

<main id="top">
<section class="shell trat" id="ficha">
  <a class="back" href="/#tratamientos">Tratamientos</a>
  <div class="trat-in">
    <div class="trat-head">
      <p class="kicker" id="t-area"></p>
      <h1 id="t-nombre"></h1>
      <p class="claim" id="t-claim" hidden></p>
      <dl class="rasgos" id="t-rasgos" hidden></dl>
    </div>
    <aside class="trat-side">
      <div class="trat-foto"></div>
      <div class="ficha group">
        <div id="t-ficha"></div>
        <div class="ficha-cta"><a class="btn btn-solid" href="/#contacto">Pedir valoración</a></div>
      </div>
    </aside>
    <div class="trat-body">
      <div class="prose" id="t-texto"></div>
      <div class="actions">
        <a class="btn btn-solid btn-lg" href="/#contacto">Pedir valoración</a>
        <a class="btn btn-gray btn-lg" href="/#tratamientos">Ver todos los tratamientos</a>
      </div>
    </div>
  </div>
</section>

<!-- Lo que va dentro del tratamiento y no se cobra aparte: el diseño previo y
     el seguimiento no son productos sueltos. Solo aparece si la ficha lo trae. -->
<section class="shell band" id="incluye" hidden>
  <header class="sec-h">
    <p class="kicker">Sin coste aparte</p>
    <h2>Incluido en el tratamiento</h2>
  </header>
  <div class="inc group" id="t-incluye"></div>
</section>

<section class="shell band" id="resultados-t" hidden>
  <header class="sec-h">
    <p class="kicker">Resultados</p>
    <h2>Antes y después</h2>
    <p class="copy">Cada paciente parte de una anatomía distinta, por eso cada tratamiento se adapta de forma personalizada. Los resultados deben interpretarse según el punto de partida, el tratamiento realizado y el seguimiento.</p>
  </header>
  <div class="cases" id="t-casos"></div>
  <p class="note">Las imágenes muestran resultados reales, pero cada caso requiere una valoración individual y no todos los pacientes obtienen exactamente la misma evolución.</p>
</section>

</main>

{pie()}

{dock()}

{hoja(cuerpo)}

<script>{js}</script>

</body>
</html>
"""


def poner(cuerpo, hueco, contenido):
    """Rellena un hueco de la maqueta. Falla si el hueco no está exactamente una
    vez: un cambio en la maqueta que deje un hueco sin rellenar publicaría la
    sección vacía sin que nadie se enterase."""
    assert cuerpo.count(hueco) == 1, f"La maqueta no tiene exactamente una vez: {hueco}"
    return cuerpo.replace(hueco, contenido)


def main():
    global EXTRA_CABEZA
    d, todos = cargar()
    css, cuerpo, js = partir_home()
    SITE.mkdir(exist_ok=True)
    EXTRA_CABEZA = icono_ios()

    cuerpo = poner(cuerpo, '<div class="index" id="index-tratamientos"></div>',
                   '<div class="index" id="index-tratamientos">\n' + indice(d) + '\n  </div>')
    cuerpo = poner(cuerpo, '<div class="index" id="index-mega"></div>',
                   '<div class="index" id="index-mega">\n' + indice(d) + '\n    </div>')
    cuerpo = poner(cuerpo, 'href="#" data-reservar', f'href="{E(RESERVAS)}"')
    cuerpo = poner(cuerpo, '<div class="cases" id="cases"></div>',
                   '<div class="cases" id="cases">\n' + galeria() + '\n  </div>')
    hueco = '<div class="filters" id="filtros" role="group" aria-label="Filtrar casos por tratamiento"></div>'
    cuerpo = poner(cuerpo, hueco, (hueco[:-len("</div>")] + "\n" + filtros() + "\n  </div>") if filtros() else "")
    cuerpo = poner(cuerpo, '<div class="quotes" id="quotes"></div>',
                   '<div class="quotes" id="quotes">\n' + perfiles() + '\n  </div>')
    # El retrato: con foto, la imagen y quién es; sin foto, la sección pasa a
    # una columna en vez de enseñar un hueco.
    hueco = '<figure class="portrait" id="retrato"></figure>'
    if retrato():
        cuerpo = poner(cuerpo, hueco,
                       '<figure class="portrait">'
                       f'<img src="/retrato.jpg" alt="{E(DOCTOR[0])}" loading="lazy" decoding="async" width="900" height="1200">'
                       f'<figcaption><b>{E(DOCTOR[0])}</b><span>{E(DOCTOR[1])}</span></figcaption></figure>')
    else:
        cuerpo = poner(cuerpo, hueco, "")
        cuerpo = poner(cuerpo, '<div class="about">', '<div class="about sin-foto">')
    # Un solo pie para todas las páginas: el de la maqueta se sustituye por el
    # de pie(), con «Tratamientos» como ancla.
    viejo = trozo(cuerpo, '<footer class="shell foot">', "</footer>")
    cuerpo = poner(cuerpo, viejo, pie(raiz=""))

    css += fondo()
    copiar_casos()

    (SITE / "goa.css").write_text(limpiar_css(css), encoding="utf-8")
    (SITE / "goa.js").write_text(js, encoding="utf-8")
    (SITE / "index.html").write_text(
        cabeza("GOA Medical Aesthetics", DESC) + "\n" + cuerpo.strip() + "\n\n</body>\n</html>\n",
        encoding="utf-8")
    (SITE / "tratamiento.html").write_text(landing(d, todos, cuerpo), encoding="utf-8")
    for slug, titulo in LEGALES:
        (SITE / f"{slug}.html").write_text(legal(slug, titulo, cuerpo, d), encoding="utf-8")
    (SITE / "vercel.json").write_text(json.dumps({
        "cleanUrls": True,
        # Con cleanUrls, /tratamiento.html redirige a /tratamiento: el destino de la
        # reescritura tiene que ser ya la URL limpia o la ruta acaba en 404.
        "rewrites": [{"source": "/tratamientos/:slug", "destination": "/tratamiento"}],
        # La ficha cambió de nombre el 18.12.2026: el enlace viejo sigue llevando a ella.
        "redirects": [{"source": "/tratamientos/tratamiento-medico-alopecia",
                       "destination": "/tratamientos/protocolo-regeneracion-capilar", "permanent": True}],
    }, indent=2) + "\n", encoding="utf-8")

    for f in ["goa.css", "goa.js", "index.html", "tratamiento.html", "vercel.json"] + \
             [f"{slug}.html" for slug, _ in LEGALES]:
        print(f"{f:20} {len((SITE/f).read_bytes()):>7,} bytes")
    print(f"{len(todos)} tratamientos con ficha propia")


if __name__ == "__main__":
    main()
