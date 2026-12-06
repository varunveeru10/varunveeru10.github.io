#!/usr/bin/env python3
"""Builds the site's HTML pages from _src/pages/*.html.

Each page file starts with a JSON block between <!--META and META--> holding:
  title, description, path (output file name), nav (active nav key, optional),
  og_image (optional), jsonld (optional list), head_extra (optional raw HTML).
Everything after the block is the page body (placed between the shared header and footer).

Run from the repo root:  python3 _src/build.py
Folders starting with "_" are not published by GitHub Pages (Jekyll), so _src stays private.
"""
import html as _html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE = "https://veebeecodes.me/"
PLAY_DEV = "https://play.google.com/store/apps/developer?id=VeeBee+Code+Apps"

NAV = [
    ("apps", "Apps", "index.html#apps"),
    ("soon", "Coming soon", "index.html#soon"),
    ("tools", "Tools", "index.html#tools"),
    ("studio", "Studio", "index.html#studio"),
]


def head(meta):
    title = _html.escape(_html.unescape(meta["title"]))
    desc = _html.escape(_html.unescape(meta["description"]))
    path = meta["path"]
    canonical = SITE if path == "index.html" else SITE + path
    og = meta.get("og_image", SITE + "assets/og-image.png")
    jsonld = ""
    if meta.get("jsonld"):
        jsonld = '\n  <script type="application/ld+json">\n' + json.dumps(meta["jsonld"], indent=2, ensure_ascii=False) + "\n  </script>"
    robots = '\n  <meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#040817">
  <title>{title}</title>
  <meta name="description" content="{desc}">{robots}
  <link rel="canonical" href="{canonical}">
  <meta property="og:site_name" content="VeeBee Code Apps">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" type="image/png" href="assets/favicon.png">
  <link rel="apple-touch-icon" sizes="180x180" href="assets/apple-touch-icon.png">
  <link rel="preload" href="assets/fonts/plus-jakarta-sans-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="site.css">{meta.get("head_extra", "")}{jsonld}
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <div class="bg" aria-hidden="true"><div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div><div class="grid"></div><div class="spot"></div><div class="grain"></div></div>
  <div class="progress" aria-hidden="true"></div>
"""


def header(active):
    links = "\n".join(
        f'        <a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
        for key, label, href in NAV
    )
    return f"""  <header class="nav">
    <div class="wrap bar">
      <a class="brand" href="index.html" aria-label="VeeBee Code Apps home"><img src="assets/img/vb-mark-light.webp" alt="" width="240" height="86"><span><b>VeeBee</b> Code Apps</span></a>
      <nav class="links" id="site-links" aria-label="Main">
{links}
      </nav>
      <a class="btn btn-primary btn-sm" data-magnetic href="{PLAY_DEV}&amp;referrer=utm_source%3Dwebsite%26utm_medium%3Dweb%26utm_campaign%3Dnav">Get the apps</a>
      <button class="menu" aria-label="Menu" aria-expanded="false" aria-controls="site-links"><span></span><span></span><span></span></button>
    </div>
  </header>
"""


FOOTER = f"""  <footer class="footer">
    <div class="wrap">
      <div class="cols">
        <div class="about">
          <a class="brand" href="index.html"><img src="assets/img/vb-mark-light.webp" alt="" width="240" height="86"><span><b>VeeBee</b> Code Apps</span></a>
          <p>An independent Android studio in Bengaluru, India. We make focused, well-crafted apps for everyday life.</p>
          <div class="social">
            <a href="mailto:contact@veebeecodes.me" aria-label="Email"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg></a>
            <a href="https://www.linkedin.com/company/veebeecodes/" aria-label="LinkedIn" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.75h4v11H3v-11Zm6.5 0h3.8v1.5h.06c.53-1 1.84-2.06 3.79-2.06 4.05 0 4.8 2.67 4.8 6.13v5.43h-4v-4.81c0-1.15-.02-2.63-1.6-2.63-1.6 0-1.85 1.25-1.85 2.55v4.89h-4v-11Z"/></svg></a>
            <a href="{PLAY_DEV}" aria-label="Google Play" rel="noopener"><img src="assets/img/play-white.webp" alt="" width="18" height="18" style="width:18px;height:auto"></a>
          </div>
        </div>
        <div>
          <h4>Apps</h4>
          <ul>
            <li><a href="index.html#finance-calculator">Finance Calculator</a></li>
            <li><a href="index.html#tamilan-calendar">Tamilan Calendar</a></li>
            <li><a href="index.html#soon">VeeBee Player <span style="color:var(--dim)">· soon</span></a></li>
            <li><a href="index.html#soon">Calendar editions <span style="color:var(--dim)">· soon</span></a></li>
          </ul>
        </div>
        <div>
          <h4>Tools</h4>
          <ul>
            <li><a href="emi-calculator.html">EMI calculator</a></li>
            <li><a href="sip-calculator.html">SIP calculator</a></li>
            <li><a href="income-tax-calculator-fy-2026-27.html">Income tax FY 2026-27</a></li>
          </ul>
        </div>
        <div>
          <h4>Studio</h4>
          <ul>
            <li><a href="mailto:contact@veebeecodes.me">contact@veebeecodes.me</a></li>
            <li><a href="privacy.html">Privacy policy</a></li>
            <li><a href="terms.html">Terms of service</a></li>
            <li><a href="disclaimer.html">Disclaimer</a></li>
          </ul>
        </div>
      </div>
      <div class="wordmark" aria-hidden="true">VeeBee</div>
      <div class="base">
        <span>© <span data-year>2026</span> VeeBee Code Apps · Bengaluru, India</span>
        <span>Google Play and the Google Play logo are trademarks of Google LLC.</span>
      </div>
    </div>
  </footer>
  <script src="site.js" defer></script>
</body>
</html>
"""


def build():
    for page in sorted((SRC / "pages").glob("*.html")):
        raw = page.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--META(.*?)META-->\s*(.*)", raw, re.S)
        if not m:
            raise SystemExit(f"{page.name}: missing META block")
        meta = json.loads(m.group(1))
        body = m.group(2).rstrip() + "\n"
        html = head(meta) + header(meta.get("nav")) + '  <main id="main">\n' + body + "  </main>\n" + FOOTER
        (ROOT / meta["path"]).write_text(html, encoding="utf-8")
        print("built", meta["path"])


if __name__ == "__main__":
    build()
