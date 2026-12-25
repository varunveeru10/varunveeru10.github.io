"""The home page."""
from parts import *

NUM = "no one two three four five six seven eight nine ten eleven twelve".split()


def wheel_css(n):
    """The opening: every app starts in one fan, then each comes to the front in turn."""
    intro, gap = 11.0, 2.0
    seg = (100 - intro) / n
    def at(d, fan=False):
        s = -1 if d < 0 else 1
        m = abs(d)
        if fan:
            return (f"transform:translate3d(calc(var(--fan)*{d:.2f}),{m ** 1.7 * 4.6:.2f}%,{-m * 70 - (30 if d > 0 else 0):.0f}px) rotateZ({d * 5:.1f}deg) rotateY({-d * 5:.1f}deg);opacity:1")
        x, y, z = s * m ** .86, m ** 1.5 * 6, -150 * min(m, 3)
        return (f"transform:translate3d(calc(var(--step)*{x:.3f}),{y:.2f}%,{z:.0f}px) rotateZ({d * 4.5:.1f}deg) rotateY({s * -min(m, 1.6) * 21:.1f}deg);opacity:{1 if m < 2.6 else 0}")
    css, k, half = [], (n - 1) // 2, n // 2
    def near(i, j):  # signed distance on a ring, so there is always a phone on both sides
        return (i - j + half) % n - half if n > 4 else i - j
    for i in range(n):
        stops = [(0, at((i + k) % n - (n - 1) / 2, True) if n > 4 else at(i - (n - 1) / 2, True))]
        prev = None
        for j in range(n):
            a, b = intro + seg * j, intro + seg * (j + 1)
            d, t0 = near(i, j), a + (seg * .10 if j else 0)
            if prev is not None and d > prev:  # goes round the back, unseen
                stops += [(t0, at(prev - 1)), (t0 + .01, at(d))]
            else:
                stops.append((t0, at(d)))
            stops.append((b - seg * .28 if j < n - 1 else 100, at(d)))
            prev = d
        css.append(kf(f"w{i}", stops))
        a, b = intro + seg * i, intro + seg * (i + 1)
        first, last = i == 0, i == n - 1
        cap = [(0, "opacity:0;visibility:hidden;transform:translateY(34px)"), (a - 4, "opacity:0;visibility:hidden;transform:translateY(34px)"), (a + 1, "opacity:1;visibility:visible;transform:none")]
        cap += [(100, "opacity:1;visibility:visible;transform:none")] if last else [(b - 7, "opacity:1;visibility:visible;transform:none"), (b - 4.2, "opacity:0;visibility:hidden;transform:translateY(-34px)"), (100, "opacity:0;visibility:hidden")]
        css.append(kf(f"c{i}", cap))
        lo, up, dn = "transform:none", "transform:translate3d(0,54%,0)", "transform:translate3d(0,-54%,0)"
        for nm, op in (("g", up), ("r", dn)):
            css.append(kf(f"{nm}{i}", [(0, lo), (max(a - 1, 0), lo), (a + 5, op), (100 if last else b - 5, op), (100, op if last else lo)] + ([] if last else [(b, lo)])))
        css.append(f".wheel .phone:nth-child({i + 1}){{--k:w{i}}}.caps>li:nth-child({i + 1}){{--k:c{i}}}.wheel .phone:nth-child({i + 1}) .reed{{--k:g{i}}}.wheel .phone:nth-child({i + 1}) .ribs{{--k:r{i}}}")
    css.append(kf("wh", [(0, "transform:translate3d(0,var(--lo),0) scale(var(--sm))"), (intro, "transform:none"), (100, "transform:none")]))
    css.append(kf("h1", [(0, "opacity:1;visibility:visible;transform:none"), (intro * .62, "opacity:0;visibility:hidden;transform:translateY(-60px) scale(.96)"), (100, "opacity:0;visibility:hidden")]))
    return "".join(css)


def hero():
    phones = "".join(phone(a, a["hero_screen"], eager=True, first=i == 0, later=None if i == 0 else BIG, sizes=BIG if i == 0 else "120px") for i, a in enumerate(APPS))
    caps = "".join(
        f'<li style="{app_vars(a)}">{icon(a, 72)}<h2>{e(a["name"])}</h2><p>{e(a["line"])}</p>'
        f'<span class="cap-row">{get_link(a, "hero_" + a["id"].replace("-", "_"))}<a class="more" href="#{a["id"]}">See the app</a></span></li>' for a in APPS)
    colors = ",".join(a["colors"]["accent"] for a in APPS)
    return f"""<section class="hero scene" data-colors="{colors}" data-rest="#1F5BFF,#7A3DFF" style="--n:{len(APPS)}"><div class="pin">
<canvas class="glassfield" aria-hidden="true"></canvas>
<div class="hero-copy"><h1><span>Apps for</span> <span>everyday</span> <span>India</span></h1>
<p>Calendars in {NUM[len(calendars())]} languages, 74 money calculators and a player for your own music and videos. Made in Bengaluru.</p>
<p class="cta"><a class="btn solid" href="#apps">See the apps</a><a class="btn" href="{e(dev_url('hero'))}" rel="noopener">Google Play</a></p></div>
<div class="wheel" aria-hidden="true">{phones}</div>
<ul class="caps">{caps}</ul>
</div></section>
"""


BIG = "(max-width:760px) 60vw, 330px"


def get_link(a, where):
    """In the opening: a real link to Google Play for live apps, a plain word for the rest."""
    if not live(a):
        return status_tag(a)
    return f'<a class="get" href="{e(play_url(a, where))}" rel="noopener" aria-label="Get {e(a["name"])} on Google Play">Get it on Google Play</a>'


def explore(a):
    return f'<a class="btn" href="/{page_file(a)}">More about {e(a["name"])}</a>' if has_page(a) else ""


def section(a, tag="section"):
    """One app, one scene. The layout (left, right, split) and the pieces come from apps.json."""
    logos = f'<div class="logos">{icon(a, 132, "ic big")}</div>' if len(a.get("icons", [])) > 1 else icon(a, 76)
    if a.get("native"):
        title = f'<h3><b lang="{a["lang"]}">{a["native"]}</b><span>{e(a["name"])}</span></h3>'
    else:
        title = f'<h2>{e(a["name"])}</h2>'
    soon = "" if live(a) else '<p class="soon-note">Behind the glass for now. It opens here the day it reaches Google Play.</p>'
    cls = "sheet" if tag == "article" else "app"
    return f"""<{tag} class="{cls} {a["status"]} lay-{a.get("layout", "left")}" id="{a["id"]}" style="{app_vars(a)}"><div class="wrap act">
<div class="act-head">{logos}{title}<p class="line">{e(a["line"])}</p></div>
{cast(a)}
<div class="act-body"><p>{nb(a["pitch"])}</p>{soon}
<p class="cta">{play_button(a, "home_" + a["id"].replace("-", "_"))}{film_button(a)}{explore(a)}{"" if live(a) else status_tag(a)}</p></div>
</div></{tag}>
"""


def calendar_section():
    cals = calendars()
    digits = "2027"
    cols = "".join(
        f'<a class="yr" href="#{a["id"]}" style="{app_vars(a)};--i:{i}"><span class="digit" aria-hidden="true">{digits[i] if i < 4 else ""}</span>'
        f'<span class="yr-phone" aria-hidden="true">{phone(a, a["home_screen"])}</span>'
        f'<span class="yr-name"><b lang="{a["lang"]}">{a["native"]}</b><span>{e(a["language"])}{"" if live(a) else ", coming soon"}</span></span></a>'
        for i, a in enumerate(cals))
    sheets = "".join(section(a, "article") for a in cals)
    return f"""<section class="cals" id="calendars">
<div class="wrap"><h2 class="big">2027, in your language</h2><p class="lede">One calendar for each language, each with its own panchangam, festivals and good times. Pick yours.</p></div>
<div class="year" style="--n:{len(cals)}">{cols}</div>
<div class="sheets">{sheets}</div>
</section>
"""


ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>'


def tools():
    links = [("/emi-calculator.html", "EMI calculator", "Home, car and personal loans"),
             ("/sip-calculator.html", "SIP calculator", "What a monthly investment could grow to"),
             ("/income-tax-calculator-fy-2026-27.html", "Income tax, FY 2026-27", "New regime or Old, side by side")]
    rows = "".join(f'<a href="{h}"><span><b>{t}</b><small>{s}</small></span>{ARROW}</a>' for h, t, s in links)
    return f"""<section class="tools" id="tools"><div class="wrap">
<h2 class="big">Work it out right here</h2><p class="lede">Slide for a quick answer, or open a full calculator. Free, right here on the site.</p>
<div class="bench">
<div class="pane calc" data-calc>
<div class="tabs" role="group" aria-label="Calculator"><button type="button" aria-pressed="true" data-mode="emi">Loan EMI</button><button type="button" aria-pressed="false" data-mode="sip">SIP</button></div>
<div class="calc-in"><div class="fields"></div>
<div class="answer"><p class="head"><span data-head-label>Monthly EMI</span><strong data-head aria-live="polite">₹21,696</strong></p>
<div class="split" aria-hidden="true"><i data-bar></i></div>
<dl><div><dt data-a-label>Principal</dt><dd data-a>₹25.00 L</dd></div><div><dt data-b-label>Total interest</dt><dd data-b>₹27.07 L</dd></div><div><dt data-t-label>Total payable</dt><dd data-t>₹52.07 L</dd></div></dl></div></div>
<p class="fine">An estimate for planning only, not financial advice. <a data-full href="/emi-calculator.html">Open the full EMI calculator</a></p>
</div>
<div class="rows">{rows}</div>
</div></div></section>
"""


def studio():
    icons = "".join(f'<a href="#{a["id"]}" aria-label="{e(a["name"])}">{icon({**a, "icons": a.get("icons", ["icon"])[:2]}, 120, "ic")}</a>' for a in APPS)
    return f"""<section class="studio" id="studio"><div class="wrap">
<div class="shelf">{icons}</div>
<h2 class="big">One small studio in Bengaluru</h2>
<p class="lede">Every app is native Android, built in Kotlin and Jetpack Compose. Free to use, supported by ads. The calendars and Finance Calculator need no account.</p>
<p class="cta"><a class="btn solid" href="{e(dev_url('home_end'))}" rel="noopener">See us on Google Play</a><a class="btn" href="{STUDIO['youtube']}" rel="noopener">Watch the films</a></p>
</div></section>
"""


def names(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def questions():
    cals = calendars()
    lv, sn = [a["language"] for a in cals if live(a)], [a["language"] for a in cals if not live(a)]
    lang = (f"{names(lv)} {'is' if len(lv) == 1 else 'are'} on Google Play today." if lv else "") + (f" {names(sn)} {'is' if len(sn) == 1 else 'are'} coming soon." if sn else "")
    mail = STUDIO["email"]
    return [
        {"q": "Are VeeBee apps free?", "a": "Yes. Our apps are free and supported by ads. Finance Calculator also has a one-time Pro purchase that removes ads and lifts its saving limits."},
        {"q": "Which calendar languages can I get?", "a": lang.strip() + " Each one follows its own calendar, festivals and good times."},
        {"q": "Do I need to create an account?", "a": "No. Finance Calculator and our calendars have no sign-up and no login."},
        {"q": "Does VeeBee offer loans, investments or financial advice?", "a": "No. Finance Calculator and the calculators on this site are for planning only. Please speak to a qualified advisor before you make a financial decision."},
        {"q": "How do I report a problem or suggest a feature?", "a": f'Write to <a href="mailto:{mail}">{mail}</a>. We read every message.', "html": True},
    ]


def build():
    q = questions()
    others = [a for a in APPS if a["kind"] != "calendar"]
    first, rest = others[0], others[1:]
    body = hero() + '<main id="main"><span class="anchor" id="apps"></span>' + section(first) + calendar_section()
    body += '<span class="anchor" id="soon"></span>' + "".join(section(a) for a in rest)
    body += tools()
    body += f'<section class="qa" id="faq"><div class="wrap narrow"><h2 class="big">Good to know</h2>{faq(q)}</div></section>'
    body += studio() + "</main>"
    n_live = sum(live(a) for a in APPS)
    meta = {
        "path": "index.html", "body": "home",
        "title": "VeeBee Code Apps | Android apps made in Bengaluru",
        "description": f"An Android studio in Bengaluru. {names([a['language'] for a in calendars()])} calendars for 2027, a Finance Calculator with 74 tools, and VeeBee Player. Free EMI, SIP and income tax calculators.",
        "share_alt": "VeeBee Code Apps: calendars, a finance calculator and a media player for Android",
        "jsonld": [
            {"@context": "https://schema.org", "@type": "Organization", "name": "VeeBee Code Apps", "url": SITE, "logo": SITE + "assets/logo-full.png",
             "email": STUDIO["email"], "address": {"@type": "PostalAddress", "addressLocality": "Bengaluru", "addressRegion": "Karnataka", "addressCountry": "IN"},
             "sameAs": [STUDIO["linkedin"], STUDIO["youtube"], STUDIO["play"]]},
            {"@context": "https://schema.org", "@type": "WebSite", "name": "VeeBee Code Apps", "url": SITE},
            {"@context": "https://schema.org", "@type": "ItemList", "name": "Apps by VeeBee Code Apps", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "item": {k: v for k, v in ld_app(a).items() if k != "@context"}} for i, a in enumerate(APPS)]},
            ld_faq(q)],
    }
    return meta, head(meta, wheel_css(len(APPS))) + header() + body + footer()
