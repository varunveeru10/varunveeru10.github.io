"""Shared pieces: page shell, phones, glass, motion. Everything reads from apps.json."""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
DATA = json.loads((SRC / "apps.json").read_text(encoding="utf-8"))
STUDIO, APPS = DATA["studio"], DATA["apps"]
SITE = STUDIO["site"]
e = html.escape


def live(a): return a["status"] == "live"
def page_file(a): return a["id"] + ".html"
def has_page(a): return "page" in a
def calendars(): return [a for a in APPS if a["kind"] == "calendar"]
def status_word(a): return "On Google Play" if live(a) else "Coming soon"
def film_ok(a): return bool(a["film"]["youtube"] or a["film"].get("file")) and (live(a) or not a["film"]["says_on_play"])


def play_url(a, where):
    return (f"https://play.google.com/store/apps/details?id={a['package']}"
            f"&referrer=utm_source%3Dwebsite%26utm_medium%3Dweb%26utm_campaign%3D{where}")


def dev_url(where):
    return f"{STUDIO['play']}&referrer=utm_source%3Dwebsite%26utm_medium%3Dweb%26utm_campaign%3D{where}"


def play_button(a, where):
    """The Google Play badge. Nothing at all while the app is "soon"."""
    if not live(a):
        return ""
    return (f'<a class="play" href="{e(play_url(a, where))}" rel="noopener" aria-label="Get {e(a["name"])} on Google Play">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#00D7FE" d="M3.6 1.8 13.4 12l-9.8 10.2a1.6 1.6 0 0 1-.6-1.3V3.1c0-.5.2-1 .6-1.3Z"/><path fill="#00F076" d="m16.8 8.5-3.4 3.5-9.8-10.2c.4-.3 1-.3 1.6 0l11.6 6.7Z"/><path fill="#FF3A44" d="m16.8 15.5-11.6 6.7c-.6.3-1.2.3-1.6 0l9.8-10.2 3.4 3.5Z"/><path fill="#FFD500" d="m20.5 10.6-3.7-2.1-3.4 3.5 3.4 3.5 3.7-2.1c1-.6 1-2.2 0-2.8Z"/></svg>'
            '<span><small>Get it on</small><b>Google Play</b></span></a>')


def film_button(a):
    if not film_ok(a):
        return ""
    f = a["film"]
    wide = f' data-wide="{e(a["film_wide"])}"' if a.get("film_wide") else ""
    local = "" if f["youtube"] else f' data-file="/{e(f["file"])}"'
    return (f'<button class="btn film" type="button" data-film="{e(f["youtube"])}"{local}{wide} data-title="{e(a["name"])} film">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.2v13.6a.8.8 0 0 0 1.2.7l10.6-6.8a.8.8 0 0 0 0-1.4L9.2 4.5a.8.8 0 0 0-1.2.7Z" fill="currentColor"/></svg>'
            f'Watch the film<span class="dur">{f["seconds"]} sec</span></button>')


def status_tag(a):
    return f'<span class="tag {"is-live" if live(a) else "is-soon"}">{status_word(a)}</span>'


def app_vars(a):
    c = a["colors"]
    return f'--accent:{c["accent"]};--light:{c["light"]};--deep:{c["deep"]}'


def icon(a, size=64, cls="ic"):
    names = a.get("icons", ["icon"])
    imgs = "".join(f'<img src="/assets/apps/{a["id"]}/{n}.webp" alt="" width="{size}" height="{size}" loading="lazy" decoding="async">' for n in names)
    return f'<span class="{cls}{" two" if len(names) > 1 else ""}">{imgs}</span>'


def img_size(path):
    """Width and height from a webp file's own header."""
    b = (ROOT / path.lstrip("/")).read_bytes()[:30]
    if b[12:16] == b"VP8X": return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if b[12:16] == b"VP8L":
        n = int.from_bytes(b[21:25], "little"); return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def cut_w(name, w):
    """Pieces called cut-* carry a 6% margin each side for their baked shadow."""
    return round(w * 1.12, 2) if name.startswith("cut-") else w


def shot(a, name, eager=False, sizes="(max-width:760px) 62vw, 320px", alt=True, first=False, later=None):
    s = a["screens"][name]
    base = f'/assets/apps/{a["id"]}/{name}'
    load = 'fetchpriority="high"' if first else "" if eager else 'loading="lazy"'
    if later: load += f' data-sizes="{later}"'
    return (f'<img class="shot" src="{base}-sm.webp" srcset="{base}-sm.webp 360w, {base}-md.webp 480w, {base}.webp {s["w"]}w" sizes="{sizes}" '
            f'width="{s["w"]}" height="{s["h"]}" alt="{e(s["alt"]) if alt else ""}" {load} decoding="async">')


RIBS = 11


def reed(a, name):
    """Ribbed glass in front of a screen: each rib shows a squeezed slice of the same picture, as fluted glass does."""
    s = a["screens"][name]
    k = 46  # how much of the screen's width one squeezed picture takes, in % of the pane
    ribs = "".join(f'<i style="--x:{(50 - (i + .5) * k) / RIBS:.2f}cqw"></i>' for i in range(RIBS))
    return (f'<div class="reed" aria-hidden="true" style="--img:url(/assets/apps/{a["id"]}/{name}-sm.webp);'
            f'--bs:{k}cqw {100 * s["h"] / s["w"]:.1f}cqw"><div class="ribs">{ribs}</div></div>')


def lifts(a, name, cls=""):
    s = a["screens"][name]
    sz = lambda l: img_size(f'/assets/apps/{a["id"]}/{l["img"]}.webp')
    out = "".join(
        f'<img class="lift z{l["z"]}" src="/assets/apps/{a["id"]}/{l["img"]}.webp" alt="" width="{sz(l)[0]}" height="{sz(l)[1]}" loading="lazy" decoding="async" '
        f'style="left:{l["x"]}%;top:{l["y"]}%;width:{cut_w(l["img"], l["w"])}%;--r:{l.get("rot", 0)}deg;--in:{round((50 - l["x"]) * .3, 1)}%">'
        for l in s.get("lifts", []))
    return f'<div class="lifts {cls}" style="aspect-ratio:{s["w"]}/{s["h"]}">{out}</div>' if out else ""


def phone(a, name, eager=False, glass=None, cls="", style="", sizes=None, lift=True, **kw):
    """A phone with real thickness: a back plate, a metal edge and the face, stacked in 3D."""
    glass = (not live(a)) if glass is None else glass
    if sizes: kw["sizes"] = sizes
    return (f'<div class="phone {cls}" style="--ar:{a["ratio"]};{style}"><span class="p-back"></span><span class="p-edge"></span>'
            f'<div class="p-face"><div class="p-screen">{shot(a, name, eager, **kw)}{reed(a, name) if glass else ""}</div></div>'
            f'{lifts(a, name) if lift else ""}</div>')


def cast(a, ratio=None):
    """The app's own picture on the home page: its real screens and cards, set out as apps.json says."""
    out = ""
    for i, c in enumerate(a["scene"]):
        pos = f'left:{c["x"]}%;top:{c["y"]}%;--m:{c.get("move", 8)};'
        if "phone" in c:
            out += (f'<div class="bit" style="{pos}width:{c["w"]}%">' + phone(a, c["phone"], lift=c.get("lift", False), sizes=f'(max-width:999px) {c["w"]}vw, {round(c["w"] * 7)}px',
                    style=f'--pw:{c["w"]}cqw;transform:rotateY({c.get("turn", 0)}deg) rotateZ({c.get("tilt", 0)}deg)') + "</div>")
        else:
            f = f'/assets/apps/{a["id"]}/{c["img"]}.webp'
            w, h = img_size(f)
            out += f'<img class="bit" src="{f}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async" style="{pos}width:{cut_w(c["img"], c["w"])}%;--r:{c.get("rot", 0)}deg">'
    return f'<div class="cast" aria-hidden="true"{f" style=aspect-ratio:{ratio}" if ratio else ""}>{out}</div>'


def nb(t):
    """Keeps figures like 2026-27 on one line."""
    return re.sub(r"(\d{4}-\d{2})", r'<span class="nb">\1</span>', e(t))


# ---------- motion: keyframes written for however many items there are ----------
def kf(name, stops):
    return f"@keyframes {name}{{" + "".join(f"{max(0, min(100, p)):.2f}%{{{css}}}" for p, css in sorted(stops, key=lambda t: t[0])) + "}"


def head(meta, css=""):
    t, d = e(meta["title"]), e(meta["description"])
    path = "" if meta["path"] == "index.html" else meta["path"]
    url, og = SITE + path, SITE + meta.get("share", "assets/share/home.jpg")
    ld = "".join('\n<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>" for x in meta.get("jsonld", []))
    robots = '\n<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">{robots}
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#040817">
<meta property="og:site_name" content="VeeBee Code Apps">
<meta property="og:type" content="website">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(meta.get('share_alt', meta['title']))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>
<script>(function(d){{if(!matchMedia("(prefers-reduced-motion:reduce)").matches&&innerHeight>=520){{d.classList.add("fx");if(!(window.CSS&&CSS.supports("animation-timeline","view()")))d.classList.add("fx-js")}}}})(document.documentElement)</script>
<link rel="stylesheet" href="/vb.css">
{f"<style>{css}</style>" if css else ""}{ld}
</head>
<body{f' class="{meta["body"]}"' if meta.get("body") else ""}{f' style="{meta["style"]}"' if meta.get("style") else ""}>
<a class="skip" href="#main">Skip to content</a>
"""


NAV = [("Apps", "/#apps"), ("Calendars", "/#calendars"), ("Calculators", "/#tools"), ("Studio", "/#studio")]


def header():
    links = "".join(f'<a href="{h}">{l}</a>' for l, h in NAV)
    return f"""<header class="nav"><div class="bar">
<a class="brand" href="/" aria-label="VeeBee Code Apps, home"><img src="/assets/img/vb-mark-light.webp" alt="" width="240" height="86"><span>VeeBee Code Apps</span></a>
<nav id="menu" aria-label="Main">{links}</nav>
<a class="btn small" href="{e(dev_url('nav'))}" rel="noopener">Google Play</a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><i></i><i></i></button>
</div></header>
"""


def footer():
    def app_link(a):
        href = "/" + page_file(a) if has_page(a) else "/#" + a["id"]
        return f'<li><a href="{href}">{e(a["name"])}</a>{"" if live(a) else " <small>soon</small>"}</li>'
    return f"""<footer class="foot"><div class="wrap">
<div class="cols">
<div><h2>Apps</h2><ul>{"".join(app_link(a) for a in APPS)}</ul></div>
<div><h2>Calculators</h2><ul><li><a href="/emi-calculator.html">EMI calculator</a></li><li><a href="/sip-calculator.html">SIP calculator</a></li><li><a href="/income-tax-calculator-fy-2026-27.html">Income tax, FY 2026-27</a></li></ul></div>
<div><h2>Follow</h2><ul><li><a href="{e(STUDIO['play'])}" rel="noopener">Google Play</a></li><li><a href="{STUDIO['youtube']}" rel="noopener">YouTube</a></li><li><a href="{STUDIO['linkedin']}" rel="noopener">LinkedIn</a></li></ul></div>
<div><h2>Contact and legal</h2><ul><li><a href="mailto:{STUDIO['email']}">{STUDIO['email']}</a></li><li><a href="/privacy.html">Privacy policy</a></li><li><a href="/terms.html">Terms of service</a></li><li><a href="/disclaimer.html">Disclaimer</a></li></ul></div>
</div>
<div class="sign" aria-hidden="true"><img src="/assets/img/vb-sign.webp" alt="" width="900" height="323" loading="lazy" decoding="async"></div>
<p class="base">© <span data-year>2026</span> VeeBee Code Apps, Bengaluru, India. Google Play and the Google Play logo are trademarks of Google LLC.</p>
</div></footer>
<script src="/vb.js" defer></script>
</body>
</html>
"""


def faq(items):
    return '<div class="faq">' + "".join(f'<details><summary><span>{nb(i["q"])}</span></summary><p>{i["a"] if i.get("html") else e(i["a"])}</p></details>' for i in items) + "</div>"


def ld_app(a):
    x = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": a["name"], "operatingSystem": "Android",
         "applicationCategory": a["category"], "description": a["summary"], "image": f'{SITE}assets/apps/{a["id"]}/icon.webp',
         "author": {"@type": "Organization", "name": "VeeBee Code Apps", "url": SITE}}
    if has_page(a): x["url"] = SITE + page_file(a)
    if live(a):
        x["installUrl"] = f"https://play.google.com/store/apps/details?id={a['package']}"
        x["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "INR"}
    return x


def ld_faq(items):
    import re
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", i["a"])}} for i in items]}
