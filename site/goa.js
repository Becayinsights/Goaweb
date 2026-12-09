/* Comportamiento de todas las páginas. build.py lo saca a /goa.js y lo carga
   también en las fichas y en las legales, así que cada bloque comprueba que
   existe lo que va a tocar: en una ficha no hay filtros ni reseñas. */
(function(){
  "use strict";
  /* Por debajo de este ancho la navegación baja a la barra de pestañas. Es el
     mismo 900 del bloque COMPACTO del CSS: si se toca uno, se toca el otro. */
  var COMPACTO=900;
  function id(x){ return document.getElementById(x); }
  function lista(sel,raiz){ return Array.prototype.slice.call((raiz||document).querySelectorAll(sel)); }
  /* Como mucho una vez por fotograma: el scroll dispara decenas por segundo. */
  function porFotograma(fn){
    var cola=false;
    return function(){ if(cola) return; cola=true; requestAnimationFrame(function(){ cola=false; fn(); }); };
  }
  var reduce=matchMedia("(prefers-reduced-motion: reduce)");
  var island=id("island"), mega=id("mega"), tabs=id("navd");
  var drops=lista(".drop");
  if(!island) return;

  /* ── 1 · La isla se asienta en cuanto la página se mueve ── */
  function asentar(){ island.classList.toggle("on", window.scrollY > 12); }
  asentar();
  addEventListener("scroll", porFotograma(asentar), {passive:true});

  /* ── 2 · Sección activa ──
     El menú tiene que decir dónde estás. Manda la última sección cuyo borde
     superior ha cruzado una línea alta de la pantalla: con la línea en el
     centro, cuando todo cabe en una pantalla se marca una sección cualquiera.
     Y al pulsar un enlace manda ese destino hasta que la persona vuelve a
     mover la página, porque en pantallas muy altas el final de la página
     llega antes de que la última sección cruce la línea. */
  var enlaces=lista("#nav a, #navd a").filter(function(a){ return (a.getAttribute("href")||"").charAt(0)==="#"; });
  var secciones=lista("main section[id]");
  var forzado="", marcar=function(){};
  if(enlaces.length && secciones.length){
    var actual=null;
    marcar=function(){
      var linea=Math.min(innerHeight*.4, 320), mejor="";
      secciones.forEach(function(s){ if(s.getBoundingClientRect().top <= linea) mejor=s.id; });
      if(forzado) mejor=forzado;
      if(mejor===actual) return;
      actual=mejor;
      drops.forEach(function(b){ b.classList.toggle("here", mejor==="tratamientos"); });
      enlaces.forEach(function(a){
        var on=a.getAttribute("href")==="#"+mejor;
        a.classList.toggle("here", on);
        if(on) a.setAttribute("aria-current","true"); else a.removeAttribute("aria-current");
      });
    };
    marcar();
    addEventListener("scroll", porFotograma(marcar), {passive:true});
    addEventListener("resize", porFotograma(marcar));
    document.addEventListener("click", function(e){
      var a=e.target.closest ? e.target.closest('a[href^="#"]') : null;
      if(a && a.getAttribute("href").length > 1){ forzado=a.getAttribute("href").slice(1); marcar(); }
    });
    ["wheel","touchmove","keydown"].forEach(function(ev){
      addEventListener(ev, function(){ forzado=""; }, {passive:true});
    });
  }

  /* ── 3 · La marca: entrada y reposo ──
     La entrada se vuelve a lanzar cuando las fuentes están listas: si no, el
     gesto se gasta mientras el navegador todavía pinta con la de reserva. */
  function repetirEntrada(){
    if(reduce.matches) return;
    island.classList.remove("intro");
    void island.offsetWidth;
    island.classList.add("intro");
  }
  var arrancada=false;
  function arrancar(){ if(arrancada) return; arrancada=true; setTimeout(repetirEntrada,180); }
  if(document.fonts && document.fonts.ready){ document.fonts.ready.then(arrancar); }
  if(document.readyState==="complete"){ arrancar(); } else { addEventListener("load",arrancar); }
  setTimeout(arrancar,1400);
  /* Dos estados y no un bucle: con la página quieta la marca se pliega en el
     isologo y ahí se queda; en cuanto se vuelve a mover, se abre en GOA. */
  var REPOSO=2500, ultimo=Date.now();
  function actividad(){ ultimo=Date.now(); island.classList.remove("reposo"); }
  ["scroll","wheel","pointerdown","keydown","touchstart"].forEach(function(ev){
    addEventListener(ev, actividad, {passive:true});
  });
  /* La clase de la entrada se retira al acabar: su «fill both» deja congelados
     el transform y la opacidad, y con ellos congelados el plegado no se ve. */
  island.addEventListener("animationend", function(e){
    if(e.animationName==="goIn") island.classList.remove("intro");
  });
  setInterval(function(){
    if(reduce.matches || document.hidden) return;
    if(Date.now() - ultimo < REPOSO) return;
    if(island.classList.contains("intro")) return;
    island.classList.add("reposo");
  }, 250);

  /* ── 4 · Desplegable de tratamientos ──
     Cuelga de la isla leyendo su posición real y termina antes de la barra de
     pestañas, así que no depende de ninguna medida escrita a mano. */
  if(mega && drops.length){
    var conRaton=matchMedia("(hover:hover) and (pointer:fine)").matches;
    var ancho=function(){ return innerWidth > COMPACTO; };
    var colocar=function(){
      var r=island.getBoundingClientRect(), techo=r.bottom + 8, suelo=innerHeight - 16;
      var rt=tabs ? tabs.getBoundingClientRect() : null;
      if(rt && rt.height) suelo=rt.top - 10;
      mega.style.top=techo + "px";
      mega.style.left=r.left + "px";
      mega.style.width=r.width + "px";
      mega.style.maxHeight=Math.max(180, suelo - techo) + "px";
    };
    var abrir=function(v){
      if(v) colocar();
      mega.hidden=!v;
      drops.forEach(function(b){ b.setAttribute("aria-expanded", String(v)); });
    };
    var cierre;
    var entrar=function(){ clearTimeout(cierre); abrir(true); };
    /* Un respiro antes de cerrar: entre el botón y el panel hay un hueco y sin
       él el menú se cerraba al cruzarlo. */
    var salir=function(){ clearTimeout(cierre); cierre=setTimeout(function(){ abrir(false); }, 180); };
    /* Con ratón y ancho de escritorio se abre al pasar por encima y el clic
       lleva a la sección; en móvil el toque abre y cierra. Mirando solo el
       puntero, en un equipo con ratón y ventana estrecha el botón navegaba y
       el panel no llegaba a abrirse. */
    drops.forEach(function(b){
      b.addEventListener("click", function(e){
        e.stopPropagation();
        if(conRaton && ancho()){
          abrir(false);
          if(id("tratamientos")){ forzado="tratamientos"; marcar(); location.hash="#tratamientos"; }
          else { location.href="/#tratamientos"; }
        } else { abrir(mega.hidden); }
      });
      /* Con teclado: flecha abajo abre y entra en la lista. */
      b.addEventListener("keydown", function(e){
        if(e.key!=="ArrowDown") return;
        e.preventDefault(); abrir(true);
        var primero=mega.querySelector("a"); if(primero) primero.focus();
      });
      if(conRaton){
        b.addEventListener("mouseenter", function(){ if(ancho()) entrar(); });
        b.addEventListener("mouseleave", function(){ if(ancho()) salir(); });
      }
    });
    if(conRaton){
      mega.addEventListener("mouseenter", function(){ if(ancho()) entrar(); });
      mega.addEventListener("mouseleave", function(){ if(ancho()) salir(); });
    }
    document.addEventListener("click", function(e){ if(!mega.hidden && !mega.contains(e.target)) abrir(false); });
    mega.addEventListener("click", function(e){ if(e.target.closest("a")) abrir(false); });
    addEventListener("keydown", function(e){
      if(e.key!=="Escape" || mega.hidden) return;
      var dentro=mega.contains(document.activeElement);
      abrir(false);
      if(dentro && drops[0]) drops[0].focus();
    });
    addEventListener("resize", function(){ if(!mega.hidden) colocar(); });
    addEventListener("scroll", function(){ if(!mega.hidden) colocar(); }, {passive:true});
  }

  /* ── 5 · Casos: filtro y tope ──
     En ancho son una rejilla con tope —nueve a la vista y el resto a un
     botón—; en móvil son una tira que se desliza y ahí van todos, que no
     ocupan más alto por ser más. */
  var caja=id("cases");
  if(caja){
    var TOPE=9;
    var chips=lista("#filtros .chip"), casos=lista(".case", caja), mas=id("mas-casos");
    var enTira=matchMedia("(max-width:700px)");
    /* No hay botón «Todos» (el doctor lo retiró): se entra por el primer
       tratamiento de la tira. Sin filtros, se enseñan todos. */
    var filtro=chips.length ? chips[0].getAttribute("data-f") : "all", abierto=false;
    var pintar=function(){
      var n=0, sinTope=abierto || enTira.matches;
      casos.forEach(function(c){
        var cats=" " + (c.getAttribute("data-cat") || "") + " ";
        var encaja=filtro==="all" || cats.indexOf(" " + filtro + " ") > -1;
        if(encaja) n++;
        c.hidden=!encaja || (!sinTope && n > TOPE);
      });
      caja.setAttribute("data-n", n);
      if(mas){
        mas.hidden=enTira.matches || n <= TOPE;
        mas.textContent=abierto ? "Ver menos" : "Ver los " + n + " casos";
      }
    };
    chips.forEach(function(chip){
      chip.addEventListener("click", function(){
        chips.forEach(function(c){ c.setAttribute("aria-pressed", String(c===chip)); });
        filtro=chip.getAttribute("data-f");
        abierto=false;              /* cada filtro empieza por el principio */
        pintar();
        caja.scrollLeft=0;
      });
    });
    if(mas){
      mas.addEventListener("click", function(){
        abierto=!abierto;
        pintar();
        if(!abierto) id("resultados").scrollIntoView();
      });
    }
    if(enTira.addEventListener) enTira.addEventListener("change", pintar);
    else if(enTira.addListener) enTira.addListener(pintar);
    pintar();
  }

  /* ── 6 · Reseñas: flechas, puntos y «Leer más» ── */
  var cinta=id("quotes");
  if(cinta){
    var resenas=lista(".quote", cinta), qp=id("q-prev"), qn=id("q-next"), puntos=id("q-dots"), marcas=[];
    var paso=function(){ return resenas.length > 1 ? resenas[1].offsetLeft - resenas[0].offsetLeft : cinta.clientWidth; };
    if(puntos){ resenas.forEach(function(){ marcas.push(puntos.appendChild(document.createElement("i"))); }); }
    var estado=function(){
      var max=cinta.scrollWidth - cinta.clientWidth, x=cinta.scrollLeft;
      var k=max <= 4 ? 0 : (x >= max - 4 ? resenas.length - 1 : Math.round(x / paso()));
      if(qp) qp.disabled=x < 4;
      if(qn) qn.disabled=x >= max - 4;
      marcas.forEach(function(m,i){ m.classList.toggle("on", i===k); });
    };
    if(qp) qp.addEventListener("click", function(){ cinta.scrollBy({left:-paso(), behavior:"smooth"}); });
    if(qn) qn.addEventListener("click", function(){ cinta.scrollBy({left:paso(), behavior:"smooth"}); });
    cinta.addEventListener("scroll", porFotograma(estado), {passive:true});
    addEventListener("resize", porFotograma(estado));
    estado();
    /* El botón solo existe donde el texto se corta de verdad, y eso depende
       del ancho y de la fuente: se mide al cargar las fuentes y al cambiar de
       tamaño la ventana. */
    var medir=function(){
      resenas.forEach(function(f){
        if(f.classList.contains("open")) return;
        var cuerpo=f.querySelector(".quote-body"), boton=f.querySelector(".q-more");
        var corta=cuerpo.scrollHeight - cuerpo.clientHeight > 4;
        if(corta && !boton){
          boton=document.createElement("button");
          boton.type="button"; boton.className="q-more"; boton.textContent="Leer más";
          f.appendChild(boton);
        } else if(!corta && boton){
          boton.parentNode.removeChild(boton);
        }
      });
    };
    medir();
    if(document.fonts && document.fonts.ready) document.fonts.ready.then(medir);
    addEventListener("load", medir);
    addEventListener("resize", porFotograma(medir));
  }

  /* ── 7 · La hoja ──
     Un <dialog> nativo: el foco, Escape y el velo los pone el navegador. Aquí
     solo se rellena, se abre y se cierra con su salida. Donde no hay
     showModal (navegadores de antes de 2022) la reseña se abre en su sitio y
     las fotos no se amplían: nada se rompe. */
  var hoja=id("hoja");
  var conHoja=!!(hoja && typeof hoja.showModal==="function");
  function abrirHoja(clase, titulo, sub, nodo){
    var c=id("hoja-cuerpo"), s=id("hoja-sub");
    hoja.className="hoja " + clase;
    id("hoja-titulo").textContent=titulo || "";
    s.textContent=sub || ""; s.hidden=!sub;
    c.textContent=""; c.appendChild(nodo);
    hoja.showModal();
    c.scrollTop=0;
  }
  function cerrarHoja(){
    if(!hoja.open || hoja.classList.contains("saliendo")) return;
    if(reduce.matches){ hoja.close(); return; }
    hoja.classList.add("saliendo");
    setTimeout(function(){ hoja.classList.remove("saliendo"); hoja.close(); }, 190);
  }
  if(conHoja){
    id("hoja-cerrar").addEventListener("click", cerrarHoja);
    hoja.addEventListener("cancel", function(e){ e.preventDefault(); cerrarHoja(); });
    /* Un clic en el velo llega al propio <dialog>: se cierra si cae fuera de
       su caja. */
    hoja.addEventListener("click", function(e){
      if(e.target!==hoja) return;
      var r=hoja.getBoundingClientRect();
      if(e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) cerrarHoja();
    });
  }
  document.addEventListener("click", function(e){
    if(!e.target.closest) return;
    /* Un antes y después: las dos fotos grandes. En móvil se ve una y un
       control segmentado —o un toque en la foto— alterna con la otra en el
       mismo sitio, que es como mejor se compara. */
    var foto=e.target.closest("button.slot");
    if(foto && conHoja){
      var ficha=foto.closest(".case"), det=ficha ? ficha.querySelector(".case-det") : null;
      var zoom=document.createElement("div"), fotos=document.createElement("div"), seg=document.createElement("div");
      var figs=[], bots=[];
      var elegir=function(k){
        figs.forEach(function(f,i){ f.classList.toggle("on", i===k); });
        bots.forEach(function(b,i){ b.setAttribute("aria-pressed", String(i===k)); });
      };
      zoom.className="zoom"; fotos.className="zoom-fotos"; seg.className="seg";
      seg.setAttribute("role","group"); seg.setAttribute("aria-label","Ver el antes o el después");
      lista("img", foto).forEach(function(img,i){
        var f=document.createElement("figure"), im=document.createElement("img");
        var pie=document.createElement("figcaption"), b=document.createElement("button");
        im.src=img.currentSrc || img.src; im.alt=img.alt; im.width=750; im.height=938;
        pie.textContent=img.alt;
        b.type="button"; b.textContent=img.alt;
        b.addEventListener("click", function(){ elegir(i); });
        f.appendChild(im); f.appendChild(pie); fotos.appendChild(f); seg.appendChild(b);
        figs.push(f); bots.push(b);
      });
      fotos.addEventListener("click", function(){
        if(getComputedStyle(seg).display==="none") return;   /* en ancho se ven las dos */
        elegir(figs[0].classList.contains("on") ? 1 : 0);
      });
      elegir(0);
      zoom.appendChild(fotos); zoom.appendChild(seg);
      abrirHoja("hoja-caso", (ficha && ficha.getAttribute("data-t")) || "Antes y después", det ? det.textContent : "", zoom);
      return;
    }
    /* Una reseña entera. */
    var leer=e.target.closest(".q-more");
    if(leer){
      var q=leer.closest(".quote");
      if(!conHoja){ q.classList.add("open"); leer.parentNode.removeChild(leer); return; }
      var texto=document.createElement("blockquote"), n=q.querySelector(".perfil-n"), tr=q.querySelector(".perfil-t");
      texto.className="quote-body";
      texto.textContent=q.querySelector(".quote-body").textContent;
      abrirHoja("hoja-resena", n ? n.textContent : "Reseña", tr ? tr.textContent : "", texto);
    }
  });
})();
