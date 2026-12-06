"""Genera la web de Ruwa en dist/.

Uso:
  1. python tools/media.py   "E:\\CLAUDE ANDY\\Ruwa\\Portfolio"   (prepara videos nuevos)
  2. python tools/grafica.py "E:\\CLAUDE ANDY\\Ruwa\\Portfolio"   (prepara imágenes de Gráfica)
  3. python build.py                                              (arma dist/)
Cloudflare corre el paso 3 solo cada vez que se sube un cambio a GitHub.

Textos: data/site.json · Videos: data/trabajos.json · Gráfica: data/grafica.json

Páginas que genera:
  /                      inicio
  /trabajos/             todos los videos, con filtros
  /trabajos/<slug>/      una página por video, con su descripción
  /grafica/              proyectos de diseño gráfico
  /grafica/<slug>/       una página por proyecto, con su galería
  /servicios/  /packs/  /contacto/
"""
import html, json, os, shutil
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
MEDIA = os.path.join(ROOT, "media")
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
    "back": '<path d="M19 12H5"/><path d="M11 6l-6 6 6 6"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "sound": '<path d="M11 5L6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
}


def icon(name, size=24, cls=""):
    return (f'<svg class="ic {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{ICONS[name]}</svg>')


def slugify(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "".join(ch if ch.isalnum() else "-" for ch in s).strip("-")


def wa_link(c, text=None):
    return f"https://wa.me/{c['whatsapp']}?text={quote(text or c['mensaje'])}"


NAV = [("trabajos/", "Trabajos", "trabajos"), ("grafica/", "Gráfica", "grafica"),
       ("servicios/", "Servicios", "servicios"), ("packs/", "Packs", "packs"), ("contacto/", "Contacto", "contacto")]


def page(site, r, path, title, desc, body, active="", og_img="media/showreel.jpg", cta=True):
    """Arma una página completa. r = prefijo relativo hasta la raíz ('' o '../' o '../../')."""
    c = site["contacto"]
    wa = wa_link(c)
    ig = f"https://instagram.com/{c['instagram']}"
    dom = site.get("dominio", "")
    canonical = f'<link rel="canonical" href="{dom}/{path}">' if dom else ""
    og = f"{dom}/{og_img}" if dom else r + og_img
    nav = "".join(f'<a href="{r}{h}"{" aria-current=page" if k == active else ""}>{E(t)}</a>' for h, t, k in NAV)
    cta_band = "" if not cta else f"""
<section class="band">
  <div class="band-in reveal">
    <img class="band-mark" src="{r}img/ruwa-r.png" alt="" width="80" height="78">
    <div><h2>¿Hacemos <strong>el próximo?</strong></h2>
    <p>Contanos tu idea y la llevamos a diseño, video y motion.</p></div>
    <a class="btn btn-acc btn-lg" href="{wa}" target="_blank" rel="noopener">{icon("wa", 22)}<span>Escribinos</span></a>
  </div>
</section>"""
    full_title = title if title.startswith("Ruwa") else f"{title} · Ruwa"
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
{canonical}
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0E1413">
<link rel="icon" type="image/png" href="{r}img/favicon-64.png">
<link rel="apple-touch-icon" href="{r}img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}css/style.css">
</head>
<body class="pg-{active or 'inicio'}">
<header class="top" id="top">
  <a class="brand" href="{r or './'}" aria-label="Ruwa, inicio"><img src="{r}img/ruwa-r.png" alt="" width="34" height="33"><span>Ruwa</span></a>
  <nav class="nav" id="nav" aria-label="Secciones">{nav}</nav>
  <a class="btn btn-sm btn-acc top-wa" href="{wa}" target="_blank" rel="noopener">{icon("wa", 18)}<span>Escribinos</span></a>
  <button class="nav-toggle" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav">{icon("menu", 24)}</button>
</header>

<main>
{body}
{cta_band}
</main>

<footer class="foot">
  <img src="{r}img/ruwa-logo.png" alt="Ruwa" width="54" height="73">
  <p>{E(site["lema"][0])} {E(site["lema"][1])}</p>
  <nav class="foot-nav" aria-label="Pie">{nav}</nav>
  <p class="foot-small">{E(c["ciudad"])} · <a href="{wa}" target="_blank" rel="noopener">{E(c["whatsapp_texto"])}</a> · <a href="{ig}" target="_blank" rel="noopener">@{E(c["instagram"])}</a></p>
</footer>

<dialog class="player" id="player" aria-label="Reproductor de video">
  <div class="player-box">
    <button class="player-close" aria-label="Cerrar">{icon("close", 22)}</button>
    <video class="player-video" controls playsinline></video>
    <div class="player-info"><h3 class="player-title"></h3><p class="player-desc"></p></div>
  </div>
</dialog>

<script src="{r}js/main.js" defer></script>
</body>
</html>
"""


def head(kicker, h2, lead="", cls=""):
    lead_html = f'<p class="sec-lead">{E(lead)}</p>' if lead else ""
    return f'<div class="sec-head reveal {cls}"><p class="kicker">{E(kicker)}</p><h2>{h2}</h2>{lead_html}</div>'


def page_head(kicker, h1, lead=""):
    lead_html = f'<p class="sec-lead">{E(lead)}</p>' if lead else ""
    return f'<section class="phead"><div class="phead-in"><p class="kicker">{E(kicker)}</p><h1>{h1}</h1>{lead_html}</div></section>'


# ---------- tarjetas ----------

def work_card(w, r, i=0):
    f = " ".join(slugify(ct) for ct in w["categorias"])
    vert = w.get("vertical")
    tags = "".join(f"<span>{E(ct)}</span>" for ct in w["categorias"])
    m = f'{r}media/{w["slug"]}'
    blur = f'<img class="work-blur" src="{m}.jpg" alt="">' if vert else ""
    return (f'<article class="work reveal{" is-vertical" if vert else ""}" data-cats="{f}" style="--d:{(i % 3) * 70}ms">'
            f'<a class="work-btn" href="{r}trabajos/{w["slug"]}/">'
            f'<span class="work-media">{blur}<img class="work-img" src="{m}.jpg" alt="{E(w["cliente"])} · {E(w["titulo"])}" '
            f'loading="{"eager" if i < 3 else "lazy"}" decoding="async">'
            f'<video muted loop playsinline preload="none" data-src="{m}-preview.mp4"></video>'
            f'<span class="work-play">{icon("play", 22)}</span></span>'
            f'<span class="work-info"><span class="work-client">{E(w["cliente"])}</span>'
            f'<span class="work-title">{E(w["titulo"])}</span><span class="work-tags">{tags}</span></span>'
            f'</a></article>')


def gp_card(p, r, i=0):
    imgs = p["imagenes"]
    cover = imgs[0]
    f = " ".join(slugify(ct) for ct in p["categorias"])
    stack = "".join(
        f'<img class="gp-img gp-img-{k}" src="{r}media/grafica/{p["slug"]}/{im["thumb"]}" alt="" loading="lazy" decoding="async">'
        for k, im in enumerate(imgs[:3]))
    return (f'<article class="gp reveal" data-cats="{f}" style="--d:{(i % 3) * 70}ms">'
            f'<a class="gp-btn" href="{r}grafica/{p["slug"]}/">'
            f'<span class="gp-media"><img class="gp-blur" src="{r}media/grafica/{p["slug"]}/{cover["thumb"]}" alt="">{stack}'
            f'<span class="gp-count">{icon("grid", 16)}{len(imgs)}</span></span>'
            f'<span class="work-info"><span class="work-client">{E(p["cliente"])}</span>'
            f'<span class="work-title">{E(p["titulo"])}</span>'
            f'<span class="work-tags">{"".join(f"<span>{E(ct)}</span>" for ct in p["categorias"])}</span></span>'
            f'</a></article>')


def filters(items, label):
    cats = []
    for w in items:
        for ct in w["categorias"]:
            if ct not in cats:
                cats.append(ct)
    btns = '<button class="flt is-on" data-f="*">Todos</button>' + "".join(
        f'<button class="flt" data-f="{slugify(ct)}">{E(ct)}</button>' for ct in cats)
    return f'<div class="filters reveal" role="group" aria-label="{E(label)}">{btns}</div>'


def services_list(site):
    return "".join(
        f'<li class="svc reveal" style="--d:{i*60}ms"><span class="chip">{icon(s["icono"], 30)}</span>'
        f'<h3>{E(s["nombre"])}</h3><p>{E(s["texto"])}</p></li>'
        for i, s in enumerate(site["servicios"]))


def more_link(href, text):
    return f'<div class="more reveal"><a class="btn btn-ghost" href="{href}"><span>{E(text)}</span>{icon("arrow", 18)}</a></div>'


# ---------- páginas ----------

def p_inicio(site, works, graf):
    r = ""
    lema = site["lema"]
    wa = wa_link(site["contacto"])
    marquee = "".join(f'<span>{E(s["nombre"])}</span><i aria-hidden="true">✦</i>' for s in site["servicios"])
    dest = [w for w in works if w.get("destacado")][:6]
    if len(dest) < 6:
        dest += [w for w in works if w not in dest][:6 - len(dest)]
    gdest = [p for p in graf if p.get("destacado")][:3] or graf[:3]
    clientes = []
    for w in works + graf:
        if w["cliente"] not in clientes and w["cliente"] != "Evento":
            clientes.append(w["cliente"])
    svc_mini = "".join(f'<li><span class="chip chip-sm">{icon(s["icono"], 22)}</span>{E(s["nombre"])}</li>' for s in site["servicios"])
    body = f"""
<section class="hero" id="inicio">
  <div class="hero-in">
    <p class="kicker">{E(site["kicker"])}</p>
    <h1><span>{E(lema[0])}</span><strong>{E(lema[1])}</strong></h1>
    <p class="hero-sub">{E(site["descripcion"])}</p>
    <div class="hero-cta">
      <a class="btn btn-acc" href="{wa}" target="_blank" rel="noopener">{icon("wa", 18)}<span>Contanos tu idea</span></a>
      <a class="btn btn-ghost" href="trabajos/"><span>Ver trabajos</span>{icon("arrow", 18)}</a>
    </div>
  </div>
  <div class="hero-reel">
    <button class="reel-frame" data-video="media/showreel.mp4" data-poster="media/showreel.jpg" data-title="Showreel Ruwa" data-desc="Lo que hacemos, en 36 segundos." aria-label="Ver showreel con sonido">
      <video class="hero-video" src="media/showreel.mp4" poster="media/showreel.jpg" autoplay muted loop playsinline preload="auto"></video>
      <span class="reel-label"><span class="reel-play">{icon("play", 20)}</span><span>Showreel <em>· con sonido</em></span></span>
    </button>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee-track">{marquee * 3}</div></div>

<section class="sec sec-dark2">
  <div class="sec-row">{head("Trabajos", "Video y <strong>motion.</strong>")}
  {more_link("trabajos/", f"Ver los {len(works)} trabajos")}</div>
  <div class="works">{"".join(work_card(w, r, i) for i, w in enumerate(dest))}</div>
</section>

<section class="sec">
  <div class="sec-row">{head("Gráfica", "Diseño que <strong>se reconoce.</strong>")}
  {more_link("grafica/", "Ver toda la gráfica")}</div>
  <div class="works">{"".join(gp_card(p, r, i) for i, p in enumerate(gdest))}</div>
</section>

<section class="sec sec-pet svc-strip">
  <div class="svc-strip-in reveal">
    <div><p class="kicker">Lo que hacemos</p><h2>Una idea, <strong>todos los formatos.</strong></h2></div>
    <ul class="svc-mini">{svc_mini}</ul>
    <div class="svc-strip-cta"><a class="btn btn-light" href="servicios/"><span>Servicios</span>{icon("arrow", 18)}</a>
    <a class="btn btn-ghost" href="packs/"><span>Packs para redes</span>{icon("arrow", 18)}</a></div>
  </div>
</section>

<section class="sec clients">
  <p class="kicker reveal">Trabajamos con</p>
  <ul class="client-list reveal">{"".join(f"<li>{E(x)}</li>" for x in clientes)}</ul>
</section>"""
    return page(site, r, "", f"Ruwa · {site['kicker']}", site["descripcion"], body, "")


def p_trabajos(site, works):
    r = "../"
    body = page_head("Trabajos", "Video y <strong>motion.</strong>",
                     "Lanzamientos, productos, eventos y redes. Pasá el mouse para ver un adelanto y entrá a cada uno para verlo completo.")
    body += f"""
<section class="sec sec-tight">
  {filters(works, "Filtrar trabajos")}
  <div class="works">{"".join(work_card(w, r, i) for i, w in enumerate(works))}</div>
</section>"""
    return page(site, r, "trabajos/", "Trabajos", "Videos, motion y eventos hechos por Ruwa.", body, "trabajos")


def p_trabajo(site, works, w):
    r = "../../"
    c = site["contacto"]
    i = works.index(w)
    prev_w, next_w = works[i - 1], works[(i + 1) % len(works)]
    mismo = [x for x in works if x is not w and x["cliente"] == w["cliente"]]
    otros = [x for x in works if x is not w and x not in mismo]
    mas = (mismo + otros)[:3]
    m = f'{r}media/{w["slug"]}'
    vert = w.get("vertical")
    hicimos = "".join(f"<li>{E(h)}</li>" for h in w.get("hicimos", []))
    tags = "".join(f'<a href="{r}trabajos/#{slugify(ct)}">{E(ct)}</a>' for ct in w["categorias"])
    texto = f'<p class="wp-text">{E(w["texto"])}</p>' if w.get("texto") else ""
    body = f"""
<section class="wp{" is-vertical" if vert else ""}">
  <a class="crumb" href="{r}trabajos/">{icon("back", 18)}<span>Trabajos</span></a>
  <div class="wp-grid">
    <div class="wp-player">
      <video controls playsinline preload="metadata" poster="{m}.jpg" src="{m}.mp4"></video>
    </div>
    <div class="wp-info">
      <div class="wp-a">
      <p class="kicker">{E(w["cliente"])}</p>
      <h1>{E(w["titulo"])}</h1>
      <p class="wp-lead">{E(w["descripcion"])}</p>
      </div>
      <div class="wp-b">
      {texto}
      {f'<h2 class="wp-h">Qué hicimos</h2><ul class="wp-list">{hicimos}</ul>' if hicimos else ""}
      <div class="wp-tags">{tags}</div>
      <a class="btn btn-acc" href="{wa_link(c, f"Hola Ruwa, vi {w['titulo']} ({w['cliente']}) en la web y quiero algo así.")}" target="_blank" rel="noopener">{icon("wa", 18)}<span>Quiero algo así</span></a>
      </div>
    </div>
  </div>
  <nav class="pn" aria-label="Otros trabajos">
    <a class="pn-prev" href="{r}trabajos/{prev_w["slug"]}/">{icon("back", 18)}<span><small>Anterior</small>{E(prev_w["titulo"])}</span></a>
    <a class="pn-next" href="{r}trabajos/{next_w["slug"]}/"><span><small>Siguiente</small>{E(next_w["titulo"])}</span>{icon("arrow", 18)}</a>
  </nav>
</section>

<section class="sec sec-dark2">
  <div class="sec-row">{head("Más trabajos", "Seguí <strong>mirando.</strong>")}
  {more_link(f"{r}trabajos/", "Ver todos")}</div>
  <div class="works">{"".join(work_card(x, r, k) for k, x in enumerate(mas))}</div>
</section>"""
    return page(site, r, f"trabajos/{w['slug']}/", f"{w['titulo']} · {w['cliente']}", w["descripcion"], body,
                "trabajos", og_img=f"media/{w['slug']}.jpg")


def p_grafica(site, graf):
    r = "../"
    body = page_head("Gráfica", "Diseño que <strong>se reconoce.</strong>",
                     "Key visuals, piezas para redes, tarjetas y stands. Entrá a cada proyecto para ver todas las piezas.")
    body += f"""
<section class="sec sec-tight">
  {filters(graf, "Filtrar gráfica")}
  <div class="works">{"".join(gp_card(p, r, i) for i, p in enumerate(graf))}</div>
</section>"""
    return page(site, r, "grafica/", "Gráfica", "Diseño gráfico hecho por Ruwa: key visuals, redes, tarjetas y stands.",
                body, "grafica", og_img=f"media/grafica/{graf[0]['slug']}/{graf[0]['imagenes'][0]['img']}")


def p_proyecto(site, graf, p):
    r = "../../"
    c = site["contacto"]
    i = graf.index(p)
    prev_p, next_p = graf[i - 1], graf[(i + 1) % len(graf)]
    mas = ([x for x in graf if x is not p and x["cliente"] == p["cliente"]] +
           [x for x in graf if x is not p and x["cliente"] != p["cliente"]])[:3]
    base = f'{r}media/grafica/{p["slug"]}/'
    gal = "".join(
        f'<figure class="gal-it reveal" style="--d:{(k % 3) * 60}ms"><button class="gal-btn" data-full="{base}{im["img"]}" data-i="{k}" '
        f'aria-label="Ampliar imagen {k + 1} de {len(p["imagenes"])}">'
        f'<img src="{base}{im["thumb"]}" width="{im["w"]}" height="{im["h"]}" alt="{E(p["titulo"])}, pieza {k + 1}" '
        f'loading="{"eager" if k < 3 else "lazy"}" decoding="async"></button></figure>'
        for k, im in enumerate(p["imagenes"]))
    hicimos = "".join(f"<li>{E(h)}</li>" for h in p.get("hicimos", []))
    body = f"""
<section class="gproj">
  <a class="crumb" href="{r}grafica/">{icon("back", 18)}<span>Gráfica</span></a>
  <div class="gproj-head">
    <div>
      <p class="kicker">{E(p["cliente"])}</p>
      <h1>{E(p["titulo"])}</h1>
      <p class="wp-lead">{E(p["descripcion"])}</p>
    </div>
    <div class="gproj-side">
      {f'<p class="wp-text">{E(p["texto"])}</p>' if p.get("texto") else ""}
      {f'<h2 class="wp-h">Qué hicimos</h2><ul class="wp-list">{hicimos}</ul>' if hicimos else ""}
      <a class="btn btn-acc" href="{wa_link(c, f"Hola Ruwa, vi {p['titulo']} ({p['cliente']}) en la web y quiero algo así.")}" target="_blank" rel="noopener">{icon("wa", 18)}<span>Quiero algo así</span></a>
    </div>
  </div>
  <div class="gal">{gal}</div>
  <nav class="pn" aria-label="Otros proyectos">
    <a class="pn-prev" href="{r}grafica/{prev_p["slug"]}/">{icon("back", 18)}<span><small>Anterior</small>{E(prev_p["titulo"])}</span></a>
    <a class="pn-next" href="{r}grafica/{next_p["slug"]}/"><span><small>Siguiente</small>{E(next_p["titulo"])}</span>{icon("arrow", 18)}</a>
  </nav>
</section>

<section class="sec sec-dark2">
  <div class="sec-row">{head("Más gráfica", "Seguí <strong>mirando.</strong>")}
  {more_link(f"{r}grafica/", "Ver toda la gráfica")}</div>
  <div class="works">{"".join(gp_card(x, r, k) for k, x in enumerate(mas))}</div>
</section>

<dialog class="lb" id="lb" aria-label="Imagen ampliada">
  <button class="lb-close" aria-label="Cerrar">{icon("close", 22)}</button>
  <button class="lb-nav lb-prev" aria-label="Anterior">{icon("back", 22)}</button>
  <img class="lb-img" alt="">
  <button class="lb-nav lb-next" aria-label="Siguiente">{icon("arrow", 22)}</button>
  <p class="lb-count"></p>
</dialog>"""
    return page(site, r, f"grafica/{p['slug']}/", f"{p['titulo']} · {p['cliente']}", p["descripcion"], body,
                "grafica", og_img=f"media/grafica/{p['slug']}/{p['imagenes'][0]['img']}")


def p_servicios(site):
    r = "../"
    pasos = "".join(
        f'<li class="step reveal" style="--d:{i*80}ms"><span class="step-n">{E(p["n"])}</span>'
        f'<div><h3>{E(p["titulo"])}</h3><p>{E(p["texto"])}</p></div></li>'
        for i, p in enumerate(site["pasos"]))
    body = page_head("Servicios", "Una idea, <strong>todos los formatos.</strong>",
                     "Diseño, video y motion con un mismo criterio visual, para redes, pantallas y eventos.")
    body += f"""
<section class="sec sec-tight"><ul class="svcs">{services_list(site)}</ul></section>

<section class="sec sec-dark2 how" id="como">
  <div class="how-media reveal">
    <div class="phone">
      <video class="phone-video" src="{r}media/kinetico.mp4" poster="{r}media/kinetico.jpg" autoplay muted loop playsinline preload="metadata"></video>
      <button class="phone-sound" aria-label="Activar sonido">{icon("sound", 20)}</button>
    </div>
  </div>
  <div class="how-text">
    {head("Cómo trabajamos", "De la idea <strong>al movimiento.</strong>")}
    <ol class="steps">{pasos}</ol>
  </div>
</section>"""
    return page(site, r, "servicios/", "Servicios", "Diseño, video, motion, eventos, redes y video con IA.", body, "servicios")


def p_packs(site):
    r = "../"
    c = site["contacto"]
    pk = site["packs"]
    packs = "".join(
        f'<li class="pack reveal{" is-rec" if p.get("destacado") else ""}" style="--d:{i*80}ms">'
        f'{"<span class=pack-badge>Recomendado</span>" if p.get("destacado") else ""}'
        f'<span class="pack-n">Pack 0{i+1}</span><h3>{E(p["nombre"])}</h3><p>{E(p["texto"])}</p>'
        f'<a class="pack-cta" href="{wa_link(c, "Hola Ruwa, quiero la propuesta del pack " + p["nombre"] + ".")}" target="_blank" rel="noopener">Pedí la propuesta {icon("arrow", 18)}</a></li>'
        for i, p in enumerate(pk["lista"]))
    body = page_head("Para redes", f"Packs de contenido <strong>para redes.</strong>", pk["texto"])
    body += f'<section class="sec sec-tight sec-pet"><ul class="packs">{packs}</ul></section>'
    return page(site, r, "packs/", "Packs para redes", pk["texto"], body, "packs")


def p_contacto(site):
    r = "../"
    c = site["contacto"]
    ig = f"https://instagram.com/{c['instagram']}"
    body = f"""
<section class="sec contact">
  <div class="contact-in">
    <img class="contact-mark" src="{r}img/ruwa-r.png" alt="" width="120" height="117">
    <p class="kicker">Contacto</p>
    <h1>¿Hacemos <strong>el próximo?</strong></h1>
    <p class="sec-lead">Contanos tu idea y la llevamos a diseño, video y motion. Respondemos por WhatsApp.</p>
    <div class="contact-cta">
      <a class="btn btn-acc btn-lg" href="{wa_link(c)}" target="_blank" rel="noopener">{icon("wa", 22)}<span>{E(c["whatsapp_texto"])}</span></a>
      <a class="btn btn-ghost btn-lg" href="{ig}" target="_blank" rel="noopener">{icon("ig", 22)}<span>@{E(c["instagram"])}</span></a>
    </div>
    <p class="contact-city">{E(c["ciudad"])}</p>
  </div>
</section>"""
    return page(site, r, "contacto/", "Contacto", "Escribinos por WhatsApp o Instagram.", body, "contacto", cta=False)


def p_404(site):
    body = page_head("Error 404", "Esta página <strong>no existe.</strong>", "Puede que el trabajo se haya movido.")
    body += more_link("/", "Volver al inicio")
    return page(site, "/", "", "Página no encontrada", site["descripcion"], body, "")


# ---------- armado ----------

def write(rel, content):
    path = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


def main():
    load = lambda n: json.load(open(os.path.join(ROOT, "data", n), encoding="utf-8"))
    site, works, graf = load("site.json"), load("trabajos.json"), load("grafica.json")

    works = sorted(works, key=lambda w: not w.get("destacado"))
    falta = [w["slug"] for w in works if not os.path.exists(os.path.join(MEDIA, w["slug"] + ".mp4"))]
    if falta:
        print("Ojo, faltan videos procesados (corré tools/media.py):", ", ".join(falta))
        works = [w for w in works if w["slug"] not in falta]

    ok = []
    for p in graf:
        info = os.path.join(MEDIA, "grafica", p["slug"], "info.json")
        if not os.path.exists(info):
            print("Ojo, falta procesar la gráfica (corré tools/grafica.py):", p["slug"])
            continue
        p["imagenes"] = json.load(open(info, encoding="utf-8"))["imagenes"]
        ok.append(p)
    graf = sorted(ok, key=lambda p: not p.get("destacado"))

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    for d in ("css", "js", "img"):
        shutil.copytree(os.path.join(ROOT, "src", d), os.path.join(DIST, d))
    shutil.copytree(MEDIA, os.path.join(DIST, "media"),
                    ignore=shutil.ignore_patterns("*.tmp.mp4", "info.json", "showreel-vertical.*"))

    write("index.html", p_inicio(site, works, graf))
    write("trabajos/index.html", p_trabajos(site, works))
    for w in works:
        write(f"trabajos/{w['slug']}/index.html", p_trabajo(site, works, w))
    write("grafica/index.html", p_grafica(site, graf))
    for p in graf:
        write(f"grafica/{p['slug']}/index.html", p_proyecto(site, graf, p))
    write("servicios/index.html", p_servicios(site))
    write("packs/index.html", p_packs(site))
    write("contacto/index.html", p_contacto(site))
    write("404.html", p_404(site))

    dom = site.get("dominio", "")
    if dom:
        urls = ["", "trabajos/", "grafica/", "servicios/", "packs/", "contacto/"]
        urls += [f"trabajos/{w['slug']}/" for w in works] + [f"grafica/{p['slug']}/" for p in graf]
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              + "".join(f"  <url><loc>{dom}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {dom}/sitemap.xml\n")
    write("_headers", "/media/*\n  Cache-Control: public, max-age=2592000\n/img/*\n  Cache-Control: public, max-age=2592000\n")
    print(f"listo: dist/ con {len(works)} trabajos y {len(graf)} proyectos de gráfica")


if __name__ == "__main__":
    main()
