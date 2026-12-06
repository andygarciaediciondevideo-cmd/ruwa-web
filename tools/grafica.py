"""Prepara las imágenes de la sección Gráfica.

Uso:  python tools/grafica.py "E:\\CLAUDE ANDY\\Ruwa\\Portfolio"
Lee data/grafica.json y, para cada proyecto, toma las imágenes de "fuentes"
(rutas dentro del Portfolio) y genera en media/grafica/<slug>/:
  01.webp, 02.webp ...   imagen grande (hasta 1800 px)
  01-t.webp ...          miniatura (800 px)
  info.json              tamaños, para que la web reserve el espacio
Rehace un proyecto si cambia su lista de fuentes. Requiere Pillow (pip install pillow).
"""
import json, os, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "media", "grafica")


def save(im, path, side, q):
    im = im.copy()
    im.thumbnail((side, side), Image.LANCZOS)
    im.save(path, "WEBP", quality=q, method=6)
    return im.size


def main(portfolio):
    projects = json.load(open(os.path.join(ROOT, "data", "grafica.json"), encoding="utf-8"))
    for p in projects:
        d = os.path.join(OUT, p["slug"])
        info_path = os.path.join(d, "info.json")
        if os.path.exists(info_path):
            old = json.load(open(info_path, encoding="utf-8"))
            if old.get("fuentes") == p["fuentes"]:
                continue
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
        items = []
        for i, f in enumerate(p["fuentes"], 1):
            src = os.path.join(portfolio, *f.replace("\\", "/").split("/"))
            im = Image.open(src)
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            n = f"{i:02d}"
            w, h = save(im, os.path.join(d, n + ".webp"), 1800, 84)
            tw, th = save(im, os.path.join(d, n + "-t.webp"), 800, 80)
            items.append({"img": n + ".webp", "thumb": n + "-t.webp", "w": w, "h": h})
        json.dump({"fuentes": p["fuentes"], "imagenes": items}, open(info_path, "w", encoding="utf-8"), indent=1)
        print("listo:", p["slug"], len(items), "imágenes")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: python tools/grafica.py "ruta al Portfolio"')
    main(sys.argv[1])
