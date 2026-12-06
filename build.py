"""Genera la web de Ruwa en dist/.

Uso:
  1. python tools/media.py "E:\\CLAUDE ANDY\\Ruwa\\Portfolio"   (prepara videos nuevos)
  2. python build.py                                            (arma dist/)
  3. Subir dist/ a Cloudflare Pages (ver LEEME.txt)

Los textos están en data/site.json y los trabajos en data/trabajos.json.
"""
import html, json, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
E = html.escape

ICONS = {
    "pen": '<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.6 7.6"/><circle cx="11" cy="11" r="2"/>',
    "cam": '<rect x="2" y="6" width="14" height="12" rx="2"/><path d="M16 10.5l6-3.5v10l-6-3.5z"/>',
    "spark": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "waves": '<circle cx="12" cy="12" r="2"/><path d="M16.2 7.8a6 6 0 0 1 0 8.4"/><path d="M7.8 16.2a6 6 0 0 1 0-8.4"/><path d="M19.1 4.9a10 10 0 0 1 0 14.2"/><path d="M4.9 19.1a10 10 0 0 1 0-14.2"/>',
    "nodes": '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4"/><path d="M15.4 6.5l-6.8 4"/>',
    "ai": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M9 15l1.8-6h2.4L15 15"/><path d="M9.6 13h4.8"/><path d="M2 9h2M2 15h2M20 9h2M20 15h2M9 2v2M15 2v2M9 20v2M15 20v2"/>',
    "play": '<path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/>',
    "wa": '<path d="M21 12a9 9 0 0 1-13.4 7.9L3 21l1.2-4.4A9 9 0 1 1 21 12z"/><path d="M8.5 9.5c.3 2.6 2.4 4.7 5 5l1.2-1.3 1.8.8-.4 1.6c-.3.6-1.2.9-2 .8-3.8-.6-6.6-3.4-7.2-7.2-.1-.8.2-1.7.8-2l1.6-.4.8 1.8z" fill="currentColor" stroke="none"/>',
    "ig": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.8" fill="currentColor"/>',
    "arrow": '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "sound": '<path d="M11 5L6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/>',
}


def icon(name, size=24, cls=""):
    return (f'<svg class="ic {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{ICONS[name]}</svg>')


def is_vertical(slug):
    import subprocess
    p = os.path.join(ROOT, "media", slug + ".mp4")
    try:
        out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height", "-of", "csv=p=0", p]).decode().strip().split(",")
        return int(out[1]) > int(out[0])
    except Exception:
        return False


def wa_link(c, text=None):
    from urllib.parse import quote
    return f"https://wa.me/{c['whatsapp']}?text={quote(text or c['mensaje'])}"


def slugify(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "".join(ch if ch.isalnum() else "-" for ch in s).strip("-")


def render(site, works):
    c = site["contacto"]
    wa = wa_link(c)
    ig = f"https://instagram.com/{c['instagram']}"
    lema = site["lema"]

    servicios = "".join(
        f'<li class="svc reveal" style="--d:{i*60}ms"><span class="chip">{icon(s["icono"], 30)}</span>'
        f'<h3>{E(s["nombre"])}</h3><p>{E(s["texto"])}</p></li>'
        for i, s in enumerate(site["servicios"]))

    cats = []
    for w in works:
        for ct in w["categorias"]:
            if ct not in cats:
                cats.append(ct)
    filtros = '<button class="flt is-on" data-f="*">Todos</button>' + "".join(
        f'<button class="flt" data-f="{slugify(ct)}">{E(ct)}</button>' for ct in cats)

    cards = []
    for i, w in enumerate(works):
        f = " ".join(slugify(ct) for ct in w["categorias"])
        big = " is-vertical" if is_vertical(w["slug"]) else ""
        tags = "".join(f"<span>{E(ct)}</span>" for ct in w["categorias"])
        cards.append(
            f'<article class="work reveal{big}" data-cats="{f}" style="--d:{(i%3)*70}ms">'
            f'<button class="work-btn" data-video="media/{w["slug"]}.mp4" data-poster="media/{w["slug"]}.jpg" '
            f'data-title="{E(w["cliente"])} · {E(w["titulo"])}" data-desc="{E(w["descripcion"])}" '
            f'aria-label="Ver {E(w["cliente"])} · {E(w["titulo"])}">'
            f'<span class="work-media">{('<img class="work-blur" src="media/' + w["slug"] + '.jpg" alt="">') if big else ""}<img class="work-img" src="media/{w["slug"]}.jpg" alt="" loading="{"eager" if i < 6 else "lazy"}" decoding="async">'
            f'<video muted loop playsinline preload="none" data-src="media/{w["slug"]}-preview.mp4"></video>'
            f'<span class="work-play">{icon("play", 22)}</span></span>'
            f'<span class="work-info"><span class="work-client">{E(w["cliente"])}</span>'
            f'<span class="work-title">{E(w["titulo"])}</span><span class="work-tags">{tags}</span></span>'
            f'</button></article>')

    pasos = "".join(
        f'<li class="step reveal" style="--d:{i*80}ms"><span class="step-n">{E(p["n"])}</span>'
        f'<div><h3>{E(p["titulo"])}</h3><p>{E(p["texto"])}</p></div></li>'
        for i, p in enumerate(site["pasos"]))

    pk = site["packs"]
    packs = "".join(
        f'<li class="pack reveal{" is-rec" if p.get("destacado") else ""}" style="--d:{i*80}ms">'
        f'{"<span class=pack-badge>Recomendado</span>" if p.get("destacado") else ""}'
        f'<span class="pack-n">Pack 0{i+1}</span><h3>{E(p["nombre"])}</h3><p>{E(p["texto"])}</p>'
        f'<a class="pack-cta" href="{wa_link(c, "Hola Ruwa, quiero la propuesta del pack " + p["nombre"] + ".")}" target="_blank" rel="noopener">Pedí la propuesta {icon("arrow", 18)}</a></li>'
        for i, p in enumerate(pk["lista"]))

    clientes = []
    for w in works:
        if w["cliente"] not in clientes and w["cliente"] != "Evento":
            clientes.append(w["cliente"])
    marquee_items = "".join(f'<span>{E(s["nombre"])}</span><i aria-hidden="true">✦</i>' for s in site["servicios"])

    canonical = f'<link rel="canonical" href="{site["dominio"]}/">' if site.get("dominio") else ""
    og_img = (site["dominio"] + "/media/showreel.jpg") if site.get("dominio") else "media/showreel.jpg"

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ruwa · {E(site["kicker"])}</title>
<meta name="description" content="{E(site["descripcion"])}">
{canonical}
<meta property="og:title" content="Ruwa · {E(lema[0])} {E(lema[1])}">
<meta property="og:description" content="{E(site["descripcion"])}">
<meta property="og:image" content="{og_img}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0E1413">
<link rel="icon" type="image/png" href="img/favicon-64.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<header class="top" id="top">
  <a class="brand" href="#inicio" aria-label="Ruwa, inicio"><img src="img/ruwa-r.png" alt="" width="34" height="33"><span>Ruwa</span></a>
  <nav class="nav" aria-label="Secciones">
    <a href="#servicios">Servicios</a><a href="#trabajos">Trabajos</a><a href="#como">Cómo trabajamos</a><a href="#packs">Packs</a><a href="#contacto">Contacto</a>
  </nav>
  <a class="btn btn-sm btn-acc" href="{wa}" target="_blank" rel="noopener">{icon("wa", 18)}<span>Escribinos</span></a>
</header>

<main>
<section class="hero" id="inicio">
  <div class="hero-in">
    <p class="kicker">{E(site["kicker"])}</p>
    <h1><span>{E(lema[0])}</span><strong>{E(lema[1])}</strong></h1>
    <p class="hero-sub">{E(site["descripcion"])}</p>
    <div class="hero-cta">
      <a class="btn btn-acc" href="{wa}" target="_blank" rel="noopener">{icon("wa", 18)}<span>Contanos tu idea</span></a>
      <a class="btn btn-ghost" href="#trabajos"><span>Ver trabajos</span>{icon("arrow", 18)}</a>
    </div>
  </div>
  <div class="hero-reel">
    <button class="reel-frame" data-video="media/showreel.mp4" data-poster="media/showreel.jpg" data-title="Showreel Ruwa" data-desc="Lo que hacemos, en 36 segundos." aria-label="Ver showreel con sonido">
      <video class="hero-video" src="media/showreel.mp4" poster="media/showreel.jpg" autoplay muted loop playsinline preload="auto"></video>
      <span class="reel-label"><span class="reel-play">{icon("play", 20)}</span><span>Showreel <em>· con sonido</em></span></span>
    </button>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee-track">{marquee_items * 3}</div></div>

<section class="sec" id="servicios">
  <div class="sec-head reveal">
    <p class="kicker">Lo que hacemos</p>
    <h2>Una idea, <strong>todos los formatos.</strong></h2>
  </div>
  <ul class="svcs">{servicios}</ul>
</section>

<section class="sec sec-dark2" id="trabajos">
  <div class="sec-head reveal">
    <p class="kicker">Trabajos</p>
    <h2>Lo que <strong>hicimos.</strong></h2>
  </div>
  <div class="filters reveal" role="group" aria-label="Filtrar trabajos">{filtros}</div>
  <div class="works">{"".join(cards)}</div>
</section>

<section class="sec how" id="como">
  <div class="how-media reveal">
    <div class="phone">
      <video class="phone-video" src="media/kinetico.mp4" poster="media/kinetico.jpg" autoplay muted loop playsinline preload="metadata"></video>
      <button class="phone-sound" aria-label="Activar sonido">{icon("sound", 20)}</button>
    </div>
  </div>
  <div class="how-text">
    <div class="sec-head reveal">
      <p class="kicker">Cómo trabajamos</p>
      <h2>De la idea <strong>al movimiento.</strong></h2>
    </div>
    <ol class="steps">{pasos}</ol>
  </div>
</section>

<section class="sec sec-pet" id="packs">
  <div class="sec-head reveal">
    <p class="kicker">Para redes</p>
    <h2>{E(pk["titulo"].split(" para ")[0])} <strong>para redes.</strong></h2>
    <p class="sec-lead">{E(pk["texto"])}</p>
  </div>
  <ul class="packs">{packs}</ul>
</section>

<section class="sec clients">
  <p class="kicker reveal">Trabajamos con</p>
  <ul class="client-list reveal">{"".join(f"<li>{E(x)}</li>" for x in clientes)}</ul>
</section>

<section class="sec contact" id="contacto">
  <div class="contact-in reveal">
    <img class="contact-mark" src="img/ruwa-r.png" alt="" width="120" height="117">
    <h2>¿Hacemos <strong>el próximo?</strong></h2>
    <p class="sec-lead">Contanos tu idea y la llevamos a diseño, video y motion.</p>
    <div class="contact-cta">
      <a class="btn btn-acc btn-lg" href="{wa}" target="_blank" rel="noopener">{icon("wa", 22)}<span>{E(c["whatsapp_texto"])}</span></a>
      <a class="btn btn-ghost btn-lg" href="{ig}" target="_blank" rel="noopener">{icon("ig", 22)}<span>@{E(c["instagram"])}</span></a>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <img src="img/ruwa-logo.png" alt="Ruwa" width="54" height="73">
  <p>{E(lema[0])} {E(lema[1])}</p>
  <p class="foot-small">{E(c["ciudad"])} · <a href="{ig}" target="_blank" rel="noopener">@{E(c["instagram"])}</a></p>
</footer>

<dialog class="player" id="player" aria-label="Reproductor de video">
  <div class="player-box">
    <button class="player-close" aria-label="Cerrar">{icon("close", 22)}</button>
    <video class="player-video" controls playsinline></video>
    <div class="player-info"><h3 class="player-title"></h3><p class="player-desc"></p></div>
  </div>
</dialog>

<script src="js/main.js" defer></script>
</body>
</html>
"""


def main():
    site = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8"))
    works = json.load(open(os.path.join(ROOT, "data", "trabajos.json"), encoding="utf-8"))
    works = sorted(works, key=lambda w: not w.get("destacado"))
    missing = [w["slug"] for w in works if not os.path.exists(os.path.join(ROOT, "media", w["slug"] + ".mp4"))]
    if missing:
        print("Ojo, faltan videos procesados (corré tools/media.py):", ", ".join(missing))
        works = [w for w in works if w["slug"] not in missing]
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    for d in ("css", "js", "img"):
        shutil.copytree(os.path.join(ROOT, "src", d), os.path.join(DIST, d))
    shutil.copytree(os.path.join(ROOT, "media"), os.path.join(DIST, "media"),
                    ignore=shutil.ignore_patterns("*.tmp.mp4"))
    with open(os.path.join(DIST, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render(site, works))
    with open(os.path.join(DIST, "_headers"), "w") as fh:
        fh.write("/media/*\n  Cache-Control: public, max-age=2592000\n/img/*\n  Cache-Control: public, max-age=2592000\n")
    print(f"listo: dist/ con {len(works)} trabajos")


if __name__ == "__main__":
    main()
