#!/usr/bin/env python3
"""Convierte los vídeos del doctor en vídeo web y los deja en assets/video/.

    python3 herramientas/preparar_videos.py <carpeta con los .mov>

Los ficheros del Drive se llaman «video-principal-tratamientos-<algo>» y pesan
entre 43 y 148 MB cada uno: eso no se sube a un repositorio ni se le sirve a un
móvil. Aquí se recodifican a H.264 720p con audio AAC —entre 3 y 8 MB— y se
guarda además un fotograma de portada, para que la ficha no descargue un solo
byte de vídeo hasta que alguien le da al play.

El nombre de salida es el slug del tratamiento, que es como la ficha lo busca.
La tabla de abajo es la correspondencia, y está escrita a mano a propósito: los
nombres del doctor y los slugs de la web no se parecen lo bastante como para
adivinarlos, y equivocarse aquí pone el vídeo de otro tratamiento en la ficha.
"""
import pathlib, re, subprocess, sys, unicodedata

# <palabra del nombre del fichero> -> <slug de content/tratamientos.json>
SLUGS = {
    "valoracionestetica":             "primera-valoracion-estetica",
    "neuromoduladores":               "tratamiento-anti-arrugas",
    "armonizacionfacial":             "armonizacion-facial",
    "tratamientoojeras":              "ojeras",
    "aumentodelabios":                "labios",
    "bioestimulaciondepiel":          "bioestimulacion-calidad-piel",
    "rinomodelacion":                 "rinomodelacion",
    "marcacionmandibular":            "marcacion-mandibular",
    "reposiciondepomulo":             "reposicionamiento-pomulo",
    "aumentodementon":                "aumento-menton",
    "bruxismo":                       "bruxismo",
    "packfreshface":                  "pack-fresh-face",
    "valoracioncapilar":              "primera-valoracion-capilar",
    "injertocapilar":                 "injerto-capilar-fue",
    # Pendiente de confirmar con el doctor: en el Drive hay un vídeo
    # «protocoloderegeneracioncapilar» y en el catálogo no hay ningún tratamiento
    # con ese nombre. Mientras no se decida a qué ficha pertenece, no se sube.
}

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "assets" / "video"


def limpio(nombre):
    s = unicodedata.normalize("NFKD", nombre.lower())
    return re.sub(r"[^a-z0-9]", "", s.encode("ascii", "ignore").decode())


def slug_de(fichero):
    plano = limpio(fichero.stem)
    # La más larga primero: «valoracioncapilar» también contiene «capilar».
    for clave in sorted(SLUGS, key=len, reverse=True):
        if clave in plano:
            return SLUGS[clave]
    return None


def convertir(origen, slug):
    mp4 = DESTINO / f"{slug}.mp4"
    jpg = DESTINO / f"{slug}.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(origen),
        # 720 de alto como mucho, en par: H.264 no admite dimensiones impares.
        "-vf", "scale='trunc(oh*a/2)*2':'min(720,ih)'",
        "-c:v", "libx264", "-crf", "26", "-preset", "slow", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",   # empieza a verse sin bajar entero
        "-c:a", "aac", "-b:a", "96k", "-ac", "1",
        str(mp4)], check=True, capture_output=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(origen), "-ss", "0.5", "-frames:v", "1",
        "-vf", "scale='trunc(oh*a/2)*2':'min(900,ih)'", "-q:v", "4", str(jpg)],
        check=True, capture_output=True)
    return mp4, jpg


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    carpeta = pathlib.Path(sys.argv[1])
    DESTINO.mkdir(parents=True, exist_ok=True)
    sueltos = []
    for f in sorted(carpeta.iterdir()):
        if f.suffix.lower() not in (".mov", ".mp4", ".m4v", ".avi", ".webm") and f.is_file():
            # Los del Drive bajan a veces sin extensión; se intenta igual.
            if f.suffix:
                continue
        if not f.is_file():
            continue
        slug = slug_de(f)
        if not slug:
            sueltos.append(f.name)
            continue
        mp4, jpg = convertir(f, slug)
        print(f"{slug:32} {f.stat().st_size:>11,} -> {mp4.stat().st_size:>9,} bytes")
    for n in sueltos:
        print(f"sin tratamiento conocido, no se sube: {n}")


if __name__ == "__main__":
    main()
