"""Prepara los videos para la web.

Uso:  python tools/media.py "E:\\CLAUDE ANDY\\Ruwa\\Portfolio"
Lee data/trabajos.json y data/site.json, toma cada video de "fuente" (ruta dentro
del Portfolio) y genera en media/:
  <slug>.mp4          video completo para ver con sonido (720p, menos de 20 MB)
  <slug>-preview.mp4  6 segundos sin audio para la tarjeta
  <slug>.jpg          imagen de portada
Solo procesa lo que falta (borrá el archivo de media/ para rehacerlo).
Requiere ffmpeg y ffprobe instalados.
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, "media")
MAX_MB = 19  # Cloudflare Pages acepta hasta 25 MiB por archivo


def run(cmd):
    subprocess.run(cmd, check=True)


def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "stream=width,height:format=duration",
                                   "-of", "json", path]).decode()
    j = json.loads(out)
    s = j["streams"][0]
    return int(s["width"]), int(s["height"]), float(j["format"]["duration"])


def has_audio(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a",
                                   "-show_entries", "stream=index", "-of", "csv=p=0", path]).decode()
    return bool(out.strip())


def full(src, dst, long_side=1280, crf=24):
    w, h, d = probe(src)
    vert = h > w
    scale = f"scale=-2:{long_side}" if vert else f"scale={long_side}:-2"
    # tope de bitrate para que entre en MAX_MB
    kbps = int(MAX_MB * 8 * 1024 / d) - 128
    kbps = max(500, min(kbps, 4500))
    tmp = dst + ".tmp.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"{scale},fps=30,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-maxrate", f"{kbps}k",
           "-bufsize", f"{kbps*2}k", "-movflags", "+faststart"]
    cmd += ["-c:a", "aac", "-b:a", "128k"] if has_audio(src) else ["-an"]
    run(cmd + [tmp])
    os.replace(tmp, dst)
    return vert


def preview(src, dst, start, secs=6, width=640):
    w, h, d = probe(src)
    start = max(0, min(start, d - secs - 0.1))
    scale = f"scale=-2:{width}" if h > w else f"scale={width}:-2"
    tmp = dst + ".tmp.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", src, "-t", str(secs), "-an",
         "-vf", f"{scale},fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
         "-crf", "28", "-movflags", "+faststart", tmp])
    os.replace(tmp, dst)


def poster(src, dst, t, width=1280):
    w, h, d = probe(src)
    t = max(0, min(t, d - 0.5))
    scale = f"scale=-2:{width}" if h > w else f"scale={width}:-2"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1",
         "-vf", scale, "-q:v", "4", dst])


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    base = sys.argv[1]
    os.makedirs(MEDIA, exist_ok=True)
    site = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8"))
    works = json.load(open(os.path.join(ROOT, "data", "trabajos.json"), encoding="utf-8"))

    sr = site["showreel"]
    jobs = [("showreel", sr["horizontal"], 1920, 23), ("showreel-vertical", sr["vertical"], 1920, 23),
            ("kinetico", sr["kinetico"], 1280, 23)]
    for slug, rel, side, crf in jobs:
        src = os.path.join(base, rel)
        dst = os.path.join(MEDIA, slug + ".mp4")
        if not os.path.exists(dst):
            print("·", slug); full(src, dst, side, crf)
            poster(src, os.path.join(MEDIA, slug + ".jpg"), 1.0, 1920 if side == 1920 else 1280)

    for w in works:
        src = os.path.join(base, w["fuente"])
        if not os.path.exists(src):
            print("FALTA", src); continue
        for kind, fn in (("full", ".mp4"), ("prev", "-preview.mp4"), ("poster", ".jpg")):
            dst = os.path.join(MEDIA, w["slug"] + fn)
            if os.path.exists(dst):
                continue
            print("·", w["slug"], kind)
            t = w.get("poster_t", 2)
            if kind == "full":
                full(src, dst)
            elif kind == "prev":
                preview(src, dst, t)
            else:
                poster(src, dst, t)
    print("listo")


if __name__ == "__main__":
    main()
