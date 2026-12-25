"""One page per app, made from its entry in apps.json. Sections appear only when the entry has them."""
from parts import *


def story_css(n):
    u, css = 100 / n, []
    for i in range(n):
        a, b, first, last = u * i, u * (i + 1), i == 0, i == n - 1
        on, off = "opacity:1;visibility:visible;transform:none", "opacity:0;visibility:hidden;transform:translateY({}px)"
        t = [] if first else [(0, off.format(46)), (a - u * .02, off.format(40)), (a + u * .10, on)]
        if first: t.append((0, on))
        t += [(100, on)] if last else [(b - u * .16, on), (b - u * .06, off.format(-40)), (100, off.format(-40))]
        css.append(kf(f"t{i}", t))
        s = [(0, "opacity:1"), (100, "opacity:1")] if first else [(0, "opacity:0"), (a - u * .05, "opacity:0"), (a, "opacity:1"), (100, "opacity:1")]
        css.append(kf(f"s{i}", s))
        flat, up = "transform:translate(-50%,-50%) rotate(var(--r)) scale(1)", "transform:translate(-50%,-50%) translateZ(var(--z)) rotate(var(--r)) scale(var(--sc))"
        o0, o1 = "opacity:0;" + flat, "opacity:1;" + flat
        l = [(0, "opacity:1;" + up)] if first else [(0, o0), (a, o0), (a + u * .07, o1), (a + u * .34, "opacity:1;" + up)]
        l += [(100, "opacity:1;" + up)] if last else [(b - u * .24, "opacity:1;" + up), (b - u * .11, o1), (b - u * .06, o0), (100, o0)]
        css.append(kf(f"l{i}", l))
        css.append(f".story [data-i='{i}']{{--t:t{i};--s:s{i};--l:l{i}}}")
    turn = [(u * i + u * .5 * (1 if 0 < i < n - 1 else 0 if i == 0 else 2), f"transform:rotateX(5deg) rotateY({-13 if i % 2 else 13}deg) rotateZ({1.2 if i % 2 else -1.2}deg)") for i in range(n)]
    css.append(kf("turn", turn))
    return "".join(css)


def story(a, p):
    b = p["story"]
    bgs = "".join(f'<i data-i="{i}" style="--bg:{s["bg"]}"></i>' for i, s in enumerate(b))
    texts = "".join(f'<li data-i="{i}"><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></li>' for i, s in enumerate(b))
    screens = "".join(f'<div class="scr" data-i="{i}">{shot(a, s["screen"], sizes="(max-width:760px) 58vw, 340px")}</div>' for i, s in enumerate(b))
    lf = "".join(f'<div class="lset" data-i="{i}">{lifts(a, s["screen"])}</div>' for i, s in enumerate(b))
    still = "".join(f'<li style="--bg:{s["bg"]}"><div class="stage" aria-hidden="true">{phone(a, s["screen"], glass=False)}</div><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></li>' for s in b)
    return f"""<section class="story scene" style="--n:{len(b)}"><h2 class="sr">{e(p['story_title'])}</h2>
<div class="pin"><div class="washes" aria-hidden="true">{bgs}</div>
<div class="wrap duo"><ul class="beats">{texts}</ul>
<div class="stage" aria-hidden="true"><div class="phone turn" style="--ar:{a['ratio']}"><span class="p-back"></span><span class="p-edge"></span><div class="p-face"><div class="p-screen">{screens}</div></div>{lf}</div></div></div></div>
<ul class="still">{still}</ul></section>
"""


def finder(p):
    groups = "".join(f'<details class="grp"><summary><span>{e(g["name"])}<small>{len(g["tools"])} calculators</small></span></summary><ul>{"".join(f"<li>{e(t)}</li>" for t in g["tools"])}</ul></details>' for g in p["groups"])
    return f"""<section class="finder" data-finder><div class="wrap"><h2 class="big">{e(p["finder_title"])}</h2><p class="lede">{e(p["finder_text"])}</p>
<label class="search"><span class="sr">Search the calculators</span><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg><input type="search" placeholder="EMI, gold, PPF" autocomplete="off" spellcheck="false"></label>
<div class="hits" role="status" aria-live="polite"></div>
<div class="groups">{groups}</div></div></section>
"""


def pic(a, c, eager=False):
    f = f'/assets/apps/{a["id"]}/{c["img"]}.webp'
    w, h = img_size(f)
    return (f'<img class="bit" src="{f}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async" '
            f'style="left:{c["x"]}%;top:{c["y"]}%;--m:{c.get("move", 8)};width:{cut_w(c["img"], c["w"])}%;--r:{c.get("rot", 0)}deg">')


def native(a, s, tag="p", cls="native"):
    return f'<{tag} class="{cls}" lang="{a["lang"]}">{s["native"]}</{tag}>' if s.get("native") else ""


# ---------- one function for each kind of section. The page lists them in "sections" ----------
def s_story(a, p, s): return story(a, {**p, "story": s["beats"], "story_title": s["title"]} if "beats" in s else p)


def s_finder(a, p, s): return finder(p)


def s_more(a, p, s):
    pics = "".join(pic(a, c) for c in p.get("more_scene", []))
    return (f'<section class="more-bits"><div class="wrap duo">{f"""<div class="sheets2" aria-hidden="true">{pics}</div>""" if pics else ""}<div><h2 class="big">{e(p["more_title"])}</h2><div class="creed">'
            + "".join(f"<p><b>{e(m['title'])}.</b> {e(m['text'])}</p>" for m in p["more"]) + "</div></div></div></section>")


def s_try(a, p, s):
    return """<section class="try"><div class="wrap"><h2 class="big">Try three of them here</h2><div class="rows three">
<a href="/emi-calculator.html"><span><b>EMI calculator</b><small>Home, car and personal loans</small></span></a>
<a href="/sip-calculator.html"><span><b>SIP calculator</b><small>What a monthly investment could grow to</small></span></a>
<a href="/income-tax-calculator-fy-2026-27.html"><span><b>Income tax, FY 2026-27</b><small>New regime or Old, side by side</small></span></a></div></div></section>
"""


def s_scene(a, p, s):
    """A picture made of the app's own screens and cards, with a heading and a few words."""
    pts = f'<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in s["points"])}</ul>' if s.get("points") else ""
    return f"""<section class="bs lay-{s.get("layout", "left")}"{f' style="--deep:{s["bg"]}"' if s.get("bg") else ""}><div class="wrap act">
<div class="act-head"><h2>{e(s["title"])}</h2></div>
{cast({**a, "scene": s["bits"]}, s.get("ratio"))}
<div class="act-body"><p>{e(s["text"])}</p>{pts}</div></div></section>
"""


def s_arc(a, p, s):
    """The day as an arc from sunrise to sunset, with the app's own times marked on it."""
    from math import cos, sin, pi
    mins = lambda t: int(t[:2]) * 60 + int(t[3:])
    r0, r1 = mins(s["rise"]), mins(s["set"])
    def pt(t, r=430):
        k = pi * (1 - (mins(t) - r0) / (r1 - r0)); return 500 + r * cos(k), 480 - r * sin(k)
    arcs = "".join('<path class="{}" pathLength="1" style="--i:{}" d="M{:.1f} {:.1f}A430 430 0 0 1 {:.1f} {:.1f}"/>'.format("good" if x["good"] else "avoid", i, *pt(x["from"]), *pt(x["to"])) for i, x in enumerate(s["spans"]))
    items = "".join(f'<li class="{"good" if x["good"] else "avoid"}"><b lang="{a["lang"]}">{x["native"]}</b><span>{e(x["label"])}</span><strong>{e(x["time"])}</strong></li>' for x in s["spans"])
    return f"""<section class="arc"><div class="glow" aria-hidden="true"></div><div class="wrap">
<h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p>
<div class="sky"><svg viewBox="0 0 1000 520" aria-hidden="true"><path class="path" d="M70 480A430 430 0 0 1 930 480"/>{arcs}<path class="ground" d="M20 480H980"/><g class="sun"><circle cx="70" cy="480" r="26"/><circle class="halo" cx="70" cy="480" r="46"/></g></svg>
<p class="rise">Sunrise<b>{e(s["rise_text"])}</b></p><p class="day"><b>{e(s["day"])}</b>{e(s["date"])}</p><p class="sett">Sunset<b>{e(s["set_text"])}</b></p></div>
<ul class="spans">{items}</ul></div></section>
"""


def s_bands(a, p, s):
    """The day cut into panes of ribbed glass. Good ones are lit."""
    items = "".join(f'<li class="{x["mood"]}" style="--i:{i}"><span class="when">{e(x["time"])}</span><b lang="{a["lang"]}">{x["native"]}</b><span class="nm">{e(x["label"])}</span><span class="for">{e(x["text"])}</span></li>' for i, x in enumerate(s["bands"]))
    return f"""<section class="bands"><div class="wrap"><h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p></div>
<ul class="panes" tabindex="0" aria-label="{e(s["aria"])}">{items}</ul></section>
"""


def s_dates(a, p, s):
    """Tear-off sheets, one for each day."""
    items = "".join(f'<li style="--i:{i};--r:{(-2.2, 1.4, -1, 2, -1.6)[i % 5]}deg"><span>{e(s["month"])}</span><b>{x["day"]}</b><em lang="{a["lang"]}">{x["native"]}</em><small>{e(x["label"])}</small></li>' for i, x in enumerate(s["days"]))
    return f"""<section class="dates"><div class="wrap"><h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p></div>
<ul class="tears" tabindex="0" aria-label="{e(s["aria"])}">{items}</ul></section>
"""


def s_words(a, p, s):
    """A few names, set very large in the app's own script."""
    items = "".join(f'<li><b lang="{a["lang"]}">{x["native"]}</b>{f"""<span>{e(x["label"])}</span>""" if x.get("label") else ""}</li>' for x in s["words"])
    return f"""<section class="words n{len(s["words"])}"><div class="wrap"><h2>{e(s["title"])}</h2><ul>{items}</ul><p>{e(s["text"])}</p></div></section>
"""


def s_rain(a, p, s):
    drops = "".join(f'<i style="left:{(i * 61.8) % 100:.1f}%;--d:{(i * 37 % 100) / 100:.2f};--v:{1.1 + (i * 29 % 10) / 12:.2f}s;--h:{14 + i * 17 % 22}svh"></i>' for i in range(26))
    return f"""<section class="rain"><div class="drops" aria-hidden="true">{drops}</div><div class="wrap"><h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p></div></section>
"""


def s_wipe(a, p, s):
    """Two real screens in one phone. Drag, or tap a name, to go from one to the other."""
    A, B = s["a"], s["b"]
    size = "(max-width:760px) 62vw, 340px"
    return f"""<section class="wipe" data-wipe><div class="wrap duo"><div class="wipe-copy"><h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p>
<div class="tabs" role="group" aria-label="{e(s["title"])}"><button type="button" aria-pressed="false" data-to="0">{e(A["label"])}</button><button type="button" aria-pressed="false" data-to="100">{e(B["label"])}</button></div></div>
<div class="wipe-stage"><div class="phone" style="--ar:{a["ratio"]}"><span class="p-back"></span><span class="p-edge"></span><div class="p-face"><div class="p-screen">{shot(a, A["screen"], sizes=size)}<div class="over">{shot(a, B["screen"], sizes=size)}</div><i class="seam" aria-hidden="true"></i></div></div></div>
<input class="range" type="range" min="0" max="100" value="50" aria-label="{e(A["label"])} or {e(B["label"])}"></div></div></section>
"""


def s_wall(a, p, s):
    n = len(s["labels"])
    rows = -(-n // 6)
    cells = "".join(f'<li><i style="background-position:{(i % 6) * 20}% {(i // 6) * (100 / (rows - 1)):.2f}%"></i><span>{e(t)}</span></li>' for i, t in enumerate(s["labels"]))
    return f"""<section class="wall {s.get("look", "")}" style="--sprite:url(/assets/apps/{a["id"]}/wall.webp);--rows:{rows}"><div class="wrap"><h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p><ul>{cells}</ul></div></section>
"""


MOVES = {
    "updown": '<path d="M20 12v40m0-40-7 8m7-8 7 8M20 52l-7-8m7 8 7-8M46 12v40m0-40-7 8m7-8 7 8M46 52l-7-8m7 8 7-8"/>',
    "side": '<path d="M8 32h48M8 32l9-8m-9 8 9 8M56 32l-9-8m9 8-9 8"/>',
    "tap": '<circle cx="32" cy="32" r="7"/><circle cx="32" cy="32" r="16"/><circle cx="32" cy="32" r="25"/>',
    "hold": '<path d="m16 18 16 14-16 14zM34 18l16 14-16 14z"/>',
    "pinch": '<path d="M28 36 10 54m0 0v-13m0 13h13M36 28l18-18m0 0v13m0-13H41"/>'}


def s_gestures(a, p, s):
    items = "".join(f'<li><svg viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{MOVES[m["move"]]}</svg><b>{e(m["name"])}</b><span>{e(m["does"])}</span></li>' for m in s["moves"])
    return f'<section class="gest"><div class="wrap"><h2 class="big">{e(s["title"])}</h2><p class="lede">{e(s["text"])}</p><ul>{items}</ul></div></section>'


KINDS = {k[2:]: f for k, f in list(globals().items()) if k.startswith("s_")}


def others(a):
    """The other calendars, on every calendar's page."""
    if a["kind"] != "calendar": return ""
    links = "".join(f'<a href="{"/" + page_file(x) if has_page(x) else "/#" + x["id"]}" style="{app_vars(x)}">{icon(x, 72)}<span><b lang="{x["lang"]}">{x["native"]}</b><small>{e(x["name"])}{"" if live(x) else ", coming soon"}</small></span></a>' for x in calendars() if x is not a)
    return f'<section class="others"><div class="wrap"><h2 class="big">2027 in the other languages</h2><div class="kin">{links}</div></div></section>'


def build(a):
    p = a["page"]
    if len(a.get("icons", [])) > 1: mark = f'<div class="logos">{icon(a, 104, "ic big")}</div>'
    else: mark = icon(a, 88)
    hero_phone = phone(a, a["hero_screen"], eager=True, first=True, sizes="(max-width:760px) 62vw, 380px", cls="p-hero")
    behind = f'<img class="behind" src="/assets/apps/{a["id"]}/{p["behind"]}.webp" alt="" width="560" height="567" decoding="async">' if p.get("behind") else ""
    soon = "" if live(a) else f'<p class="soon-note">{status_tag(a)}</p>'
    nat = f'<p class="native" lang="{a["lang"]}">{a["native"]}</p>' if a.get("native") else ""
    body = f"""<main id="main">
<section class="ahero" data-colors="{a['colors']['accent']}" data-rest="{a['colors'].get('glow', a['colors']['accent'] + ',#2450D8')}"><canvas class="glassfield" aria-hidden="true"></canvas><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{e(a['name'])}</span></nav>
<div class="ahero-copy">{mark}{nat}<h1{' class="long"' if len(p['headline']) > 32 else ""}>{e(p['headline'])}</h1><p class="intro">{e(p['intro'])}</p>{f'<p class="cta">{play_button(a, "page_top")}{film_button(a)}</p>' if live(a) or film_ok(a) else ""}{soon}</div>
<div class="stage" aria-hidden="true">{behind}{hero_phone}</div></div></section>
"""
    for s in p["sections"]:
        body += KINDS[s["type"]](a, p, s)
    body += f'<section class="qa" id="faq"><div class="wrap narrow"><h2 class="big">Good to know</h2>{faq(p["faq"])}</div></section>' + others(a)
    end = (f'<h2 class="big">{e(a["line"])}</h2><p class="cta">{play_button(a, "page_end")}{film_button(a)}</p>' if live(a) else '<h2 class="big">Coming soon to Google Play</h2>')
    body += f'<section class="end"><div class="wrap narrow">{icon(a, 110)}{end}<p class="fine">{e(p.get("note", ""))}</p></div></section></main>'
    ld = [ld_app(a), ld_faq(p["faq"]), {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE}, {"@type": "ListItem", "position": 2, "name": a["name"], "item": SITE + page_file(a)}]}]
    if film_ok(a) and a["film"].get("youtube"):
        f = a["film"]
        ld.append({"@context": "https://schema.org", "@type": "VideoObject", "name": a["name"] + " film", "description": a["summary"], "uploadDate": f["uploaded"] + "T00:00:00+05:30", "duration": f"PT{f['seconds']}S",
                   "thumbnailUrl": f"https://i.ytimg.com/vi/{f['youtube']}/hqdefault.jpg", "embedUrl": f"https://www.youtube-nocookie.com/embed/{f['youtube']}"})
    beats = next((s.get("beats") or p["story"] for s in p["sections"] if s["type"] == "story"), None)
    meta = {"path": page_file(a), "title": p["title"], "description": p["description"], "share": f"assets/share/{a['id']}.jpg", "share_alt": f"{a['name']} for Android", "body": "apppage p-" + a["id"], "style": app_vars(a), "jsonld": ld}
    return meta, head(meta, story_css(len(beats)) if beats else "") + header() + body + footer()
