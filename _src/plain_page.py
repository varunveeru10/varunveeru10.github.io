"""Privacy, terms, disclaimer and the "page not found" page. The legal words are in _src/pages and are used exactly as written there."""
import html
from parts import *


def legal(name, short):
    s = (ROOT / "_src/pages" / f"{name}.html").read_text(encoding="utf-8")
    m = re.match(r"\s*<!--META\s*(\{.*?\})\s*META-->", s, re.S)
    info, s = json.loads(m.group(1)), s[m.end():]
    title = re.search(r'<h1 class="page-title">(.*?)</h1>', s, re.S).group(1)
    date = re.search(r'<p class="meta"[^>]*>(.*?)</p>', s, re.S)
    text = re.search(r'<article class="prose glass">(.*)</article>', s, re.S).group(1)
    meta = {"path": name + ".html", "title": html.unescape(info["title"]), "description": html.unescape(info["description"]), "share_alt": "VeeBee Code Apps", "body": "calcpage legal", "undated": True}
    return meta, head(meta) + header() + f"""<main id="main"><section class="chead"><div class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{short}</span></nav>
<h1>{title}</h1>{f'<p class="intro">{date.group(1)}</p>' if date else ""}</div></section>
<article class="prose wrap">{text}</article></main>""" + footer()


def missing():
    meta = {"path": "404.html", "title": "Page not found | VeeBee Code Apps", "description": "This page doesn't exist. See our Android apps or try the free EMI, SIP and income tax calculators.", "noindex": True, "body": "calcpage lost", "undated": True}
    apps = "".join(f'<a href="/{page_file(a)}">{icon(a, 72)}<span>{e(a["name"])}</span></a>' for a in APPS if has_page(a))
    return meta, head(meta) + header() + f"""<main id="main"><section class="gone"><p class="n404" aria-hidden="true"><i>4</i><i>0</i><i>4</i></p><div class="wrap"><h1>This page isn't here</h1><p class="lede">It may have moved, or the address has a typo. Try one of these.</p>
<p class="cta"><a class="btn solid" href="/">Go to the home page</a><a class="btn" href="/emi-calculator.html">EMI</a><a class="btn" href="/sip-calculator.html">SIP</a><a class="btn" href="/income-tax-calculator-fy-2026-27.html">Income tax</a></p><div class="gone-apps">{apps}</div></div></section></main>""" + footer()


PAGES = [lambda: legal("privacy", "Privacy policy"), lambda: legal("terms", "Terms of service"), lambda: legal("disclaimer", "Disclaimer"), missing]
