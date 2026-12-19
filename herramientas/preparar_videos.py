#!/usr/bin/env python3
"""Convierte los vídeos del doctor en vídeo web y los deja en assets/video/.

    python3 herramientas/preparar_videos.py <carpeta con los .mov> [crf]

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
    "protocoloderegeneracioncapilar": "protocolo-regeneracion-capilar",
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


# Los del doctor vienen del iPhone en HDR (HLG, 10 bits, BT.2020). Pasados a
# 8 bits sin más se ven lavados y verdosos; aquí se llevan a luz lineal, se
# comprimen al rango SDR con «mobius» (respeta los tonos medios: la piel), se
# devuelven a BT.709 y se les baja un poco la saturación, que es lo que espera cualquier navegador.
def _hdr(origen):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=color_transfer", "-of", "csv=p=0",
                        str(origen)], capture_output=True, text=True)
    # ffprobe añade una coma al final («arib-std-b67,») cuando el vídeo lleva
    # metadatos extra, como los del iPhone: sin quitarla no se detectaba nada.
    return r.stdout.strip().split(",")[0] in ("arib-std-b67", "smpte2084")


def _filtro(origen, alto):
    if not _hdr(origen):
        return f"scale='trunc(oh*a/2)*2':'min({alto},ih)'"
    return (f"zscale=w=-2:h='min({alto},ih)':t=linear:npl=203,format=gbrpf32le,"
            "zscale=p=bt709,tonemap=mobius:desat=0,"
            "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
            # Sin esto la piel sale demasiado roja: «desat=0» conserva todo el
            # color del HDR, y en SDR se nota de más.
            "eq=saturation=0.85")


def convertir(origen, slug, crf=26):
    mp4 = DESTINO / f"{slug}.mp4"
    jpg = DESTINO / f"{slug}.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(origen),
        # 720 de alto como mucho, en par: H.264 no admite dimensiones impares.
        "-vf", _filtro(origen, 720),
        "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",   # empieza a verse sin bajar entero
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "96k", "-ac", "1",
        str(mp4)], check=True, capture_output=True)
    subprocess.run([
        "ffmpeg", "-y", "-ss", "0.5", "-i", str(origen), "-frames:v", "1",
        "-vf", _filtro(origen, 900), "-q:v", "4", str(jpg)],
        check=True, capture_output=True)
    if _hdr(origen):
        _hdr_mp4(origen, slug)
    return mp4, jpg


def _hdr_mp4(origen, slug):
    """Además, el vídeo en su HDR original (HEVC 10 bits, HLG), solo reescalado.

    Safari en iPhone, iPad y Mac lo reproduce tal como lo grabó el doctor, con
    los blancos brillando; la ficha se lo da solo a quien puede pintarlo, y el
    resto se queda con el H.264 en SDR de arriba. «hvc1» es la etiqueta que
    exige Safari: con la de por defecto («hev1») no lo reproduce.
    """
    salida = DESTINO / f"{slug}.hdr.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(origen),
        "-vf", "scale=-2:'min(720,ih)':flags=lanczos,format=yuv420p10le",
        "-c:v", "libx265", "-crf", "26", "-preset", "medium", "-tag:v", "hvc1",
        "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:"
                        "colormatrix=bt2020nc:range=limited",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67",
        "-colorspace", "bt2020nc", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "96k", "-ac", "1",
        str(salida)], check=True, capture_output=True)
    return salida


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    carpeta = pathlib.Path(sys.argv[1])
    crf = int(sys.argv[2]) if len(sys.argv) > 2 else 26   # más alto = más ligero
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
        mp4, jpg = convertir(f, slug, crf)
        print(f"{slug:32} {f.stat().st_size:>11,} -> {mp4.stat().st_size:>9,} bytes")
    for n in sueltos:
        print(f"sin tratamiento conocido, no se sube: {n}")


if __name__ == "__main__":
    main()
