#!/usr/bin/env python3
"""Builds the site. Run from anywhere:  python3 _src/build.py
Apps, statuses, films, screens and app pages all come from _src/apps.json."""
import sys, pathlib, re, datetime
sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from parts import ROOT, SITE, APPS, has_page
import home, app_page, calc_page, plain_page


def sitemap(path):
    """Adds a page to sitemap.xml the first time it is built, and dates it when its content changes."""
    f, loc, day = ROOT / "sitemap.xml", SITE + ("" if path == "index.html" else path), datetime.date.today().isoformat()
    x, found = f.read_text(encoding="utf-8"), re.compile(r"(<loc>" + re.escape(loc) + r"</loc>\s*<lastmod>)[^<]+")
    if found.search(x):
        x = found.sub(lambda m: m.group(1) + day, x)
    else:
        x = x.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{day}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>\n</urlset>")
    f.write_text(x, encoding="utf-8")


def write(meta, html):
    f = ROOT / meta["path"]
    if meta.get("undated"):
        pass
    elif not f.exists() or f.read_text(encoding="utf-8") != html or meta["path"] not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        sitemap(meta["path"])
    (ROOT / meta["path"]).write_text(html, encoding="utf-8")
    print("built", meta["path"], len(html) // 1024, "KB")


write(*home.build())
for a in APPS:
    if has_page(a):
        write(*app_page.build(a))
for page in calc_page.PAGES:
    write(*page())
for page in plain_page.PAGES:
    write(*page())
