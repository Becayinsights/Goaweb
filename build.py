#!/usr/bin/env python3
"""Genera el sitio estático de site/ a partir de la maqueta y del contenido.

    python3 build.py

- design/goa-home.html es la fuente de la home (y del sistema visual).
- content/tratamientos.json alimenta el índice, los precios y las 15 landings.
- Las landings son una sola plantilla, tratamiento.html, que resuelve el
  tratamiento por la ruta. vercel.json reescribe /tratamientos/<slug> hacia
  ella, así que las URLs son las definitivas desde ya.
"""
import json, html, os, pathlib, re

RAIZ = pathlib.Path(__file__).parent
SITE = RAIZ / "site"
E = html.escape

# Lo que se ve al compartir el enlace. Sigue con noindex hasta que sea la web
# definitiva, pero el texto ya es el del doctor, no el de una maqueta.
# A dónde lleva "Reservar cita". Vive en el proyecto de la clínica, que es donde
# está la agenda; se pasa por entorno para poder apuntar a la URL definitiva sin
# tocar el código:  RESERVAS=https://citas.dominio.es/reservar python3 build.py
RESERVAS = os.environ.get("RESERVAS", "https://goa-citas-becay.vercel.app/reservar")

DESC = ("Dr. Manuel Bengoa. Medicina estetica, medicina capilar y cirugia capilar "
        "con enfoque medico y resultados naturales.")
ICON = ('<link rel="icon" href="data:image/svg+xml,<svg xmlns=%27http://www.w3.org/2000/svg%27 '
        'viewBox=%270 0 100 100%27><circle cx=%2750%27 cy=%2750%27 r=%2742%27 fill=%27none%27 '
        'stroke=%27%23ECE8DE%27 stroke-width=%276%27/><path fill=%27%23ECE8DE%27 '
        'd=%27M48 18 L52 18 L28 80 L22 80 Z%27/><path fill=%27%23ECE8DE%27 '
        'd=%27M46 18 L54 18 L78 80 L66 80 Z%27/></svg>">')
FUENTES = ('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
           'family=Instrument+Serif:ital@0;1&family=Instrument+Sans:wght@400;500;600&'
           'family=IBM+Plex+Mono:wght@400;500&display=swap">')

EXTRA_CSS = """
/* Reglas que antes ponía el envoltorio del visor de artifacts y ahora son nuestras */
img{max-width:100%}
[hidden]{display:none!important}   /* sin esto, .case{display:flex} gana al hidden */

/* ═══════════ FICHA DE TRATAMIENTO ═══════════ */
.crumbs{display:flex;gap:10px;align-items:center;font-family:"IBM Plex Mono",monospace;
  font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-3)}
.crumbs a{text-decoration:none}
.crumbs a:hover{color:var(--ink)}
.trat{padding-top:clamp(40px,6vw,80px);padding-bottom:clamp(40px,6vw,72px)}
.trat-in{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:clamp(28px,5vw,64px);align-items:start}
@media (max-width:900px){.trat-in{grid-template-columns:1fr;gap:30px}}
.trat h1{font-size:clamp(34px,5.2vw,62px);margin:18px 0 0}
/* Hueco de la foto del tratamiento: encabeza la columna de datos */
.trat-foto{
  aspect-ratio:3/4;border:1px solid var(--rule);margin-bottom:24px;border-radius:var(--r-lg);overflow:hidden;
  background:repeating-linear-gradient(-45deg,var(--hatch) 0 1px,transparent 1px 9px);
}
/* Sin foto ni vídeo no se enseña el hueco rayado: parece una página a medias. */
.trat-foto:empty{display:none}
.trat-foto img,.trat-foto video{width:100%;height:100%;object-fit:cover;display:block;background:#000}
/* preload="none": estos vídeos pesan megas y nadie los ha pedido todavía. */
.trat-foto.con-video{background:#000;border-color:var(--rule-2)}
@media (max-width:900px){.trat-foto{aspect-ratio:4/3;margin-bottom:20px}}
.trat .lead{max-width:60ch;margin-top:22px;font-size:clamp(17px,1.6vw,19px)}
/* Las cuatro características. Rejilla de cuatro que se parte en dos al
   estrecharse: en una sola columna dejarían de leerse como un conjunto. */
.rasgos{
  display:grid;grid-template-columns:repeat(4,1fr);gap:1px;margin:30px 0 0;
  background:var(--rule);border:1px solid var(--rule);border-radius:var(--r-md);overflow:hidden;
}
.rasgos > div{background:var(--paper);padding:12px 13px 13px}
.rasgos dt{
  font-family:"IBM Plex Mono",monospace;font-size:9.5px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--ink-3);
}
.rasgos dd{
  margin:5px 0 0;font-family:"Instrument Serif",Georgia,serif;
  font-size:17px;line-height:1.25;color:var(--ink);
}
@media (max-width:620px){.rasgos{grid-template-columns:repeat(2,1fr)}}
/* La cuadrícula es una tabla de datos y los botones son la decisión: pegados
   se leen como una quinta celda. Separados, cada cosa se lee por lo que es. */
.rasgos + .actions{margin-top:clamp(28px,3.4vw,44px)}
/* El titular que algunos tratamientos traen delante del texto. */
.trat .claim{font-family:"Instrument Serif",Georgia,serif;font-size:clamp(21px,2.2vw,27px);
  line-height:1.25;color:var(--ink);margin:20px 0 0;max-width:30ch}
.trat .claim + .lead{margin-top:16px}
.trat .lead p{margin:0 0 15px}
.trat .lead p:last-child{margin-bottom:0}
.ficha{border-top:1px solid var(--rule-2)}
.ficha-row{display:flex;flex-direction:column;gap:4px;padding:13px 0;border-bottom:1px solid var(--rule)}
.ficha-k{font-family:"IBM Plex Mono",monospace;font-size:9.5px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--ink-3)}
.ficha-v{font-size:15.5px;color:var(--ink-2);line-height:1.45}
.ficha-precio .ficha-v{font-family:"Instrument Serif",serif;font-size:26px;color:var(--ink);line-height:1.1}
.inc{border-top:1px solid var(--rule-2);margin-top:30px}
.inc-b{padding:20px 0;border-bottom:1px solid var(--rule)}
.inc-b h3{font-size:20px;margin:0 0 7px}
.inc-b p{margin:0;color:var(--ink-2);font-size:15.5px;line-height:1.6;max-width:62ch}
"""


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
    """El retrato del doctor para «Sobre mí».

    Basta con dejar en assets/ una imagen que se llame retrato.* y aparece sola;
    mientras no esté, el hueco se queda como está. Se guarda a 900 px de ancho
    en vertical: más resolución no se ve en pantalla y sí se paga al cargar.
    """
    fotos = [f for f in (RAIZ / "assets").glob("retrato.*")
             if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    if not fotos:
        return ""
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
    return '\n.portrait{background:url("/retrato.jpg") center/cover no-repeat;border-color:var(--rule-2)}\n'


def cargar():
    d = json.loads((RAIZ / "content" / "tratamientos.json").read_text(encoding="utf-8"))
    todos = [(a, t) for a in d["areas"] for t in a["tratamientos"]]
    return d, todos


def partir_home():
    """Devuelve (css, cuerpo) de la maqueta de diseño."""
    src = (RAIZ / "design" / "goa-home.html").read_text(encoding="utf-8")
    css = src[src.index("<style>") + len("<style>"): src.index("</style>")]
    cuerpo = src[src.index("</style>") + len("</style>"):]
    return css, cuerpo


def cabeza(titulo, descripcion, canonica=None):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="{E(descripcion)}">
<meta name="theme-color" content="#F8F6F0">
<meta property="og:type" content="website">
<meta property="og:site_name" content="GOA Medical Aesthetics">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(descripcion)}">
<meta name="twitter:card" content="summary">
{ICON}
<title>{E(titulo)}</title>
{FUENTES}
<link rel="stylesheet" href="/goa.css">
</head>
<body>"""


# Las secciones van en el orden en que aparecen al bajar. Tratamientos no es un
# salto a una sección sino un desplegable, y por eso es lo único que en móvil se
# queda arriba, en la isla: la barra de abajo es para saltar de sección.
SECCIONES = """      <a href="/#resultados">Antes y después</a>
      <a href="/#especialidades">Especialidades</a>
      <a href="/#sobre-mi">Sobre mí</a>
      <a href="/#faq">FAQ</a>"""
DROP = ('      <button class="drop" type="button" aria-expanded="false" aria-controls="mega">'
        'Tratamientos <span class="caret" aria-hidden="true">›</span></button>')
# En la isla el desplegable ocupa su sitio por orden de scroll, entre
# especialidades y sobre mí.
LINKS = "\n".join(SECCIONES.split("\n")[:2] + [DROP] + SECCIONES.split("\n")[2:])


def isla(volver=False):
    marca = ('<span class="mark-w"><span class="mark-go">GO</span><span class="mark-fill">'
             '<svg class="mark-a" aria-hidden="true"><use href="#goa-a"/></svg>'
             '</span></span>')
    return f"""<div class="hbar">
  <header class="island intro" id="island">
    <a class="mark" href="/" aria-label="GOA Medical Aesthetics — inicio">
      {marca}
      <span class="mark-sub">Medical Aesthetics<br>Dr. Bengoa</span>
    </a>
    <nav class="nav" id="nav" aria-label="Secciones de la página">
{LINKS}
    </nav>
    <div class="hact">
      <a class="btn btn-solid btn-sm cta-top" href="/#contacto"><span class="cta-larga">Pedir valoración</span><span class="cta-corta">Valoración</span></a>
    </div>
  </header>
</div>"""


def dock():
    """La navegación de móvil vive abajo, flotante, fuera de la cabecera."""
    return f"""<div class="dock" id="dock">
  <nav class="nav" id="navd" aria-label="Secciones de la página">
{SECCIONES}
  </nav>
  <button class="navx navx-r" id="navx-r" type="button" aria-label="Más secciones">›</button>
</div>"""


def mega(d):
    """El desplegable del header, con la misma lista que la sección."""
    return f"""<div class="mega" id="mega" hidden>
  <div class="mega-in">
    <div class="index">
{indice(d)}
      </div>
    <a class="link mega-todos" href="/#tratamientos">Ver todos los tratamientos y precios <span class="arw" aria-hidden="true">→</span></a>
  </div>
</div>"""


def menu_js():
    """El comportamiento del header, común a todas las páginas que no son la
    home: tema, isla, tira de secciones, desplegable y marca en reposo."""
    return """
  var island=document.getElementById("island"), navd=document.getElementById("navd");
  addEventListener("scroll",function(){ island.classList.toggle("on", scrollY>12); },{passive:true});
  var xr=document.getElementById("navx-r");
  function edges(){ var m=navd.scrollWidth-navd.clientWidth; xr.classList.toggle("on", m>4 && navd.scrollLeft<m-4); }
  navd.addEventListener("scroll",edges,{passive:true});
  addEventListener("resize",edges); edges();
  xr.addEventListener("click",function(){ navd.scrollBy({left:150,behavior:"smooth"}); });

  var mega=document.getElementById("mega");
  var drops=Array.prototype.slice.call(document.querySelectorAll(".drop"));
  function colocar(){
    var r=island.getBoundingClientRect();
    mega.style.top=(r.bottom + 8) + "px";
    mega.style.maxHeight=(innerHeight - r.bottom - 24) + "px";
    if(innerWidth > 980){ mega.style.left=r.left + "px"; mega.style.width=r.width + "px"; }
    else { mega.style.left=mega.style.width=""; }
  }
  function abrir(v){
    if(v) colocar();
    mega.hidden=!v;
    drops.forEach(function(b){ b.setAttribute("aria-expanded", String(v)); });
  }
  var conRaton = matchMedia("(hover:hover) and (pointer:fine)").matches;
  var cierre;
  function entrar(){ clearTimeout(cierre); abrir(true); }
  function salir(){ clearTimeout(cierre); cierre=setTimeout(function(){ abrir(false); }, 180); }
  /* Con ratón y ancho de escritorio se abre al pasar por encima y el clic lleva
     a la sección; en móvil, donde el botón vive en la isla junto a la llamada,
     el toque abre y cierra. Mirando solo el puntero, en un equipo con ratón y
     ventana estrecha el botón navegaba y el panel no llegaba a abrirse. */
  drops.forEach(function(b){
    b.addEventListener("click",function(e){
      e.stopPropagation();
      if(conRaton && innerWidth > 980){ abrir(false); location.href = "/#tratamientos"; }
      else { abrir(mega.hidden); }
    });
    if(conRaton){
      b.addEventListener("mouseenter", function(){ if(innerWidth > 980) entrar(); });
      b.addEventListener("mouseleave", function(){ if(innerWidth > 980) salir(); });
      b.addEventListener("focus", function(){ if(innerWidth > 980) entrar(); });
    }
  });
  if(conRaton){
    mega.addEventListener("mouseenter", function(){ if(innerWidth > 980) entrar(); });
    mega.addEventListener("mouseleave", function(){ if(innerWidth > 980) salir(); });
  }
  document.addEventListener("click",function(e){ if(!mega.hidden && !mega.contains(e.target)) abrir(false); });
  mega.addEventListener("click",function(e){ if(e.target.closest("a")) abrir(false); });
  addEventListener("keydown",function(e){ if(e.key==="Escape" && !mega.hidden) abrir(false); });
  addEventListener("resize",function(){ if(!mega.hidden) colocar(); });
  addEventListener("scroll",function(){ if(!mega.hidden) colocar(); },{passive:true});

  /* Dos estados y no un bucle: con la página quieta la marca se pliega en el
     isologo y ahí se queda; al volver a moverse, se abre en GOA. */
  var reduce=matchMedia("(prefers-reduced-motion: reduce)"), ultimo=Date.now();
  ["scroll","wheel","pointerdown","keydown","touchstart"].forEach(function(ev){
    addEventListener(ev,function(){ ultimo=Date.now(); island.classList.remove("reposo"); },{passive:true});
  });
  island.addEventListener("animationend",function(e){
    if(e.animationName==="goIn") island.classList.remove("intro");
  });
  setInterval(function(){
    if(reduce.matches || document.hidden || Date.now()-ultimo < 2500) return;
    if(island.classList.contains("intro")) return;
    island.classList.add("reposo");
  }, 250);
"""


def sprite(cuerpo):
    ini = cuerpo.index('<svg aria-hidden="true" style="position:absolute')
    fin = cuerpo.index("</svg>", cuerpo.index("goa-iso")) + len("</svg>")
    return cuerpo[ini:fin]


def pie():
    return """<footer class="shell foot">
  <div class="foot-in">
    <div>
      <span class="mark" style="pointer-events:none">
        <span class="mark-w" style="font-size:22px">GO<svg class="mark-a" aria-hidden="true"><use href="#goa-a"/></svg></span>
      </span>
      <p class="micro" style="margin-top:12px;max-width:44ch">Medicina estética · Medicina capilar · Cirugía capilar<br>by Dr. Bengoa</p>
    </div>
    <div class="foot-links">
      <a href="/#tratamientos">Tratamientos</a>
      <a href="/aviso-legal">Aviso legal</a>
      <a href="/privacidad">Política de privacidad</a>
      <a href="/cookies">Política de cookies</a>
      <a href="/consentimientos">Consentimientos informados</a>
    </div>
  </div>
</footer>"""


def indice(d):
    """El índice de tratamientos con su precio: una sola lista para las dos cosas."""
    cols = []
    for a in d["areas"]:
        filas = "\n".join(
            f'            <li><a href="/tratamientos/{t["slug"]}">{E(t["nombre"])} '
            f'<span class="tprice">{E(t["precio_corto"])}</span>'
            f'<span class="arw" aria-hidden="true">→</span></a></li>'
            for t in a["tratamientos"])
        cols.append(f'''        <div>
          <h4>{E(a["nombre"])}</h4>
          <ul class="tlist">
{filas}
          </ul>
        </div>''')
    return "\n".join(cols)


def perfiles():
    """Cada reseña se presenta como un perfil: retrato, nombre y tratamiento.

    Nombre y foto salen del JSON y hoy están vacíos: son mensajes reales de
    pacientes y no se inventa quién los firma. Sin ellos, el círculo enseña la
    marca y el nombre queda en «Paciente».
    """
    fichas = []
    for i, t in enumerate(json.loads(
            (RAIZ / "content" / "testimonios.json").read_text(encoding="utf-8"))):
        oculto = ""          # todas a la vista: ahora se deslizan de lado
        nombre = t.get("nombre") or "Paciente"
        foto = (f'<img src="{E(t["foto"])}" alt="{E(nombre)}" width="38" height="38">'
                if t.get("foto") else
                '<svg aria-hidden="true"><use href="#goa-a"/></svg>')
        sub = (f'\n            <div class="perfil-t">{E(t["tratamiento"])}</div>'
               if t.get("tratamiento") else "")
        fichas.append(f'''        <figure class="quote"{oculto}>
          <div class="quote-perfil">
            <span class="avatar">{foto}</span>
            <span>
            <div class="perfil-n">{E(nombre)}</div>{sub}
            </span>
          </div>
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


def figura(c, visible=True):
    """Una ficha de antes y después. La imagen va con loading=lazy porque estas
    fotos están abajo del todo y no deben retrasar lo que se ve al entrar."""
    cats = " ".join(c.get("cats", []))
    pie = " · ".join(x for x in (c.get("tratamiento"), c.get("vista")) if x)
    return (
        f'        <figure class="case{"" if visible else " seen"}" data-cat="{cats}">\n'
        f'          <div class="slot con-foto">'
        f'<img src="/casos/{c["id"]}-antes.webp" alt="Antes" loading="lazy" width="750" height="938">'
        f'<img src="/casos/{c["id"]}-despues.webp" alt="Después" loading="lazy" width="750" height="938">'
        f'<span class="slot-lbl izq">Antes</span><span class="slot-lbl der">Después</span></div>\n'
        + (f'          <figcaption class="case-meta"><span class="case-det">{E(pie)}</span>'
           '</figcaption>\n' if pie else "")
        + '        </figure>')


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
        if f.suffix.lower() == ".mp4":
            hay[f.stem] = {"mp4": f.name}
    for slug in hay:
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


def galeria(slug=None):
    """Los casos de una ficha de tratamiento. Si no hay ninguno, quien llama
    esconde la sección entera."""
    elegidos = [c for c in casos() if slug is None or slug in c.get("tratamientos", [])]
    return "\n".join(figura(c, visible=False) for c in elegidos)


def filtros():
    """Los filtros salen de los casos que hay, no de una lista escrita a mano:
    un filtro que no encuentra nada es una promesa incumplida."""
    nombres = {"capilar": "Protocolo de regeneración capilar", "labios": "Labios",
               "ojeras": "Ojeras", "rino": "Rinomodelación", "armonizacion": "Armonización facial",
               "mandibula": "Marcación mandibular", "menton": "Mentón", "pomulo": "Pómulo",
               "antiarrugas": "Anti arrugas", "bruxismo": "Bruxismo"}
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
    botones = [f'        <button class="chip" type="button" data-f="{x}" '
               f'aria-pressed="{"true" if i == 0 else "false"}">{nombres.get(x, x.title())}</button>'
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

<main id="top">
<section class="shell trat">
  <nav class="crumbs" aria-label="Migas"><a href="/">Inicio</a> · <span>{E(titulo)}</span></nav>
  <h1>{E(titulo)}</h1>
  <p class="lead">Por completar.</p>
</section>
</main>

{mega(d)}

{dock()}

{pie()}

<script>
(function(){{
  "use strict";
{menu_js()}
}})();
</script>

</body>
</html>
"""


def landing(d, todos, cuerpo):
    """Una plantilla para todas las fichas; la ruta decide cuál se pinta."""
    vids = videos()
    datos = {t["slug"]: {**t, "area": a["nombre"], "tag": a["tag"],
                         **({"video": vids[t["slug"]]} if t["slug"] in vids else {})}
             for a, t in todos}
    js_datos = json.dumps(datos, ensure_ascii=False)
    js_casos = json.dumps({c["id"]: c for c in casos()}, ensure_ascii=False)
    return f"""{cabeza("Tratamiento · GOA Medical Aesthetics", DESC)}

{sprite(cuerpo)}

{isla()}

<main id="top">
<section class="shell trat" id="ficha">
  <div class="trat-in">
    <div>
      <nav class="crumbs" aria-label="Migas"><a href="/">Inicio</a> · <a href="/#tratamientos">Tratamientos</a> · <span id="crumb-area"></span></nav>
      <h1 id="t-nombre"></h1>
      <p class="claim" id="t-claim" hidden></p>
      <div class="lead" id="t-texto"></div>
      <!-- Las cuatro preguntas que hace todo el mundo en consulta antes que
           ninguna otra: cuándo se ve, cuánto se tarda, cuánto dura y si duele.
           Van arriba y en grande porque son la decisión. -->
      <dl class="rasgos" id="t-rasgos" hidden></dl>
      <div class="actions">
        <a class="btn btn-solid" href="/#contacto">Pedir valoración</a>
        <a class="btn btn-line" href="/#tratamientos">Ver todos los tratamientos</a>
      </div>
    </div>
    <aside>
      <div class="trat-foto"></div>
      <div class="ficha" id="t-ficha"></div>
    </aside>
  </div>
</section>

<!-- Lo que va dentro del tratamiento y no se cobra aparte: el diseño previo y
     el seguimiento no son productos sueltos. Solo aparece si la ficha lo trae. -->
<section class="shell band" id="incluye" hidden>
  <div class="grid">
    <div class="rail">
      <svg class="rail-mark" aria-hidden="true"><use href="#goa-a"/></svg>
      <div class="rail-k">Incluido</div>
      <div class="rail-v">Sin coste aparte</div>
    </div>
    <div class="flow">
      <h2>Incluido en el tratamiento</h2>
      <div class="inc" id="t-incluye"></div>
    </div>
  </div>
</section>

<section class="shell band" id="resultados-t" hidden>
  <div class="grid">
    <div class="rail">
      <svg class="rail-mark" aria-hidden="true"><use href="#goa-a"/></svg>
      <div class="rail-k">Resultados</div>
      <div class="rail-v">Antes y después</div>
    </div>
    <div class="flow">
      <h2>Antes y después</h2>
      <p class="copy">Cada paciente parte de una anatomía distinta, por eso cada tratamiento se adapta de forma personalizada. Los resultados deben interpretarse según el punto de partida, el tratamiento realizado y el seguimiento.</p>
      <div class="cases" id="t-casos"></div>
      <p class="notice">Las imágenes muestran resultados reales, pero cada caso requiere una valoración individual y no todos los pacientes obtienen exactamente la misma evolución.</p>
    </div>
  </div>
</section>

</main>

{mega(d)}

{dock()}

{pie()}

<script>
(function(){{
  "use strict";
  var DATOS = {js_datos};
  var slug = decodeURIComponent(location.pathname.replace(/\\/$/,"").split("/").pop() || "");
  if(!DATOS[slug]){{
    var q = new URLSearchParams(location.search).get("t");
    if(q && DATOS[q]) slug = q;
  }}
  var t = DATOS[slug];
  if(!t){{ location.replace("/#tratamientos"); return; }}

  document.title = t.nombre + " · GOA Medical Aesthetics";
  document.getElementById("crumb-area").textContent = t.area;
  document.getElementById("t-nombre").textContent = t.nombre;
  if(t.claim){{
    var claim = document.getElementById("t-claim");
    claim.textContent = t.claim; claim.hidden = false;
  }}
  /* El texto puede venir como una frase o como varios párrafos: el doctor
     escribe las fichas nuevas en varios y partirlos aquí evita un muro. */
  var cuerpo = document.getElementById("t-texto");
  [].concat(t.texto).forEach(function(parrafo){{
    var pe = document.createElement("p");
    pe.textContent = parrafo;
    cuerpo.appendChild(pe);
  }});

  var RASGOS = [["resultado","Resultado"],["aplicacion","Aplicación"],
                ["duracion","Duración"],["anestesia","Anestesia"]];
  var rasgos = document.getElementById("t-rasgos");
  var hay = 0;
  RASGOS.forEach(function(par){{
    var v = (t.ficha || {{}})[par[0]];
    if(!v) return;                 /* lo que no se ha dicho no se inventa */
    /* Cada par en su caja: así la rejilla coloca parejas y no celdas sueltas,
       y al estrecharse bajan juntas en vez de descolgarse la una de la otra.
       Un div dentro de un dl es HTML válido justo para esto. */
    var caja = document.createElement("div");
    caja.innerHTML = "<dt></dt><dd></dd>";
    caja.children[0].textContent = par[1];
    caja.children[1].textContent = v;
    rasgos.appendChild(caja);
    hay++;
  }});
  rasgos.hidden = !hay;

  /* El vídeo del tratamiento ocupa el hueco de la foto. Va con controles y
     preload="none": son vídeos de varios megas y descargarlos a todo el que
     entra, para que la mayoría no los vea, sale caro en un móvil. */
  if(t.video){{
    var hueco = document.querySelector(".trat-foto");
    hueco.classList.add("con-video");
    var v = document.createElement("video");
    v.controls = true; v.playsInline = true; v.preload = "none";
    v.setAttribute("playsinline","");
    if(t.video.poster) v.poster = "/video/" + t.video.poster;
    var src = document.createElement("source");
    src.src = "/video/" + t.video.mp4; src.type = "video/mp4";
    v.appendChild(src);
    hueco.appendChild(v);
  }}

  var ficha = document.getElementById("t-ficha");
  (t.datos || []).forEach(function(par){{
    var row = document.createElement("div");
    row.className = "ficha-row";
    row.innerHTML = '<span class="ficha-k"></span><span class="ficha-v"></span>';
    row.children[0].textContent = par[0];
    row.children[1].textContent = par[1];
    ficha.appendChild(row);
  }});
  var precio = document.createElement("div");
  precio.className = "ficha-row ficha-precio";
  precio.innerHTML = '<span class="ficha-k">Precio</span><span class="ficha-v"></span>';
  precio.children[1].textContent = t.precio;
  ficha.appendChild(precio);

  /* Los casos de este tratamiento. Si no tiene ninguno, la sección entera se
     queda fuera: mejor no prometer un antes y después que no existe. */
  var CASOS = {js_casos};
  var mios = Object.keys(CASOS).map(function(k){{ return CASOS[k]; }})
    .filter(function(c){{ return (c.tratamientos || []).indexOf(slug) > -1; }});
  if(mios.length){{
    var caja = document.getElementById("t-casos");
    mios.forEach(function(c){{
      var f = document.createElement("figure");
      f.className = "case seen";
      f.innerHTML = \'<div class="slot con-foto">\'
        + \'<img src="/casos/\' + c.id + \'-antes.webp" alt="Antes" loading="lazy">\'
        + \'<img src="/casos/\' + c.id + \'-despues.webp" alt="Después" loading="lazy">\'
        + \'<span class="slot-lbl izq">Antes</span><span class="slot-lbl der">Después</span></div>\'
        + \'<figcaption class="case-meta"><span class="case-det"></span></figcaption>\';
      f.querySelector(".case-det").textContent =
        [c.tratamiento, c.vista].filter(Boolean).join(" · ");
      caja.appendChild(f);
    }});
    document.getElementById("resultados-t").hidden = false;
  }}

  var inc = t.incluye || [];
  if(inc.length){{
    var caja = document.getElementById("t-incluye");
    inc.forEach(function(x){{
      var b = document.createElement("div");
      b.className = "inc-b";
      b.innerHTML = "<h3></h3><p></p>";
      b.children[0].textContent = x.titulo;
      b.children[1].textContent = x.texto;
      caja.appendChild(b);
    }});
    document.getElementById("incluye").hidden = false;
  }}

{menu_js()}
}})();
</script>

</body>
</html>
"""


def main():
    d, todos = cargar()
    css, cuerpo = partir_home()
    SITE.mkdir(exist_ok=True)

    cuerpo = cuerpo.replace(
        '<div class="index" id="index-tratamientos"></div>',
        '<div class="index" id="index-tratamientos">\n' + indice(d) + '\n      </div>')
    cuerpo = cuerpo.replace(
        '<div class="index" id="index-mega"></div>',
        '<div class="index" id="index-mega">\n' + indice(d) + '\n      </div>')
    cuerpo = cuerpo.replace(
        '<a class="btn btn-solid" href="#">Reservar cita</a>',
        f'<a class="btn btn-solid" href="{RESERVAS}">Reservar cita</a>')
    cuerpo = cuerpo.replace(
        '<div class="cases" id="cases"></div>',
        '<div class="cases" id="cases">\n' + galeria() + '\n      </div>')
    cuerpo = cuerpo.replace(
        '<div class="filters" id="filtros" role="group" aria-label="Filtrar casos por tratamiento"></div>',
        ('<div class="filters" id="filtros" role="group" aria-label="Filtrar casos por tratamiento">\n'
         + filtros() + '\n      </div>') if filtros() else '')
    cuerpo = cuerpo.replace(
        '<div class="quotes" id="quotes"></div>',
        '<div class="quotes" id="quotes">\n' + perfiles() + '\n      </div>')

    css += fondo()
    css += retrato()
    copiar_casos()

    (SITE / "goa.css").write_text(css + EXTRA_CSS, encoding="utf-8")
    (SITE / "index.html").write_text(
        cabeza("GOA Medical Aesthetics", DESC) + "\n" + cuerpo.rstrip() + "\n\n</body>\n</html>\n",
        encoding="utf-8")
    (SITE / "tratamiento.html").write_text(landing(d, todos, cuerpo), encoding="utf-8")
    for slug, titulo in LEGALES:
        (SITE / f"{slug}.html").write_text(legal(slug, titulo, cuerpo, d), encoding="utf-8")
    (SITE / "vercel.json").write_text(json.dumps({
        "cleanUrls": True,
        # Con cleanUrls, /tratamiento.html redirige a /tratamiento: el destino de la
        # reescritura tiene que ser ya la URL limpia o la ruta acaba en 404.
        "rewrites": [{"source": "/tratamientos/:slug", "destination": "/tratamiento"}],
    }, indent=2) + "\n", encoding="utf-8")

    for f in ["goa.css", "index.html", "tratamiento.html", "vercel.json"] + \
             [f"{slug}.html" for slug, _ in LEGALES]:
        print(f"{f:20} {len((SITE/f).read_bytes()):>7,} bytes")
    print(f"{len(todos)} tratamientos con ficha propia")


if __name__ == "__main__":
    main()
