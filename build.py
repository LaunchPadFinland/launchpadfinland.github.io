"""Builds index.html (English, default) and fi/index.html (Finnish) from content/*.yml.
en/index.html is a redirect to / so old /en/ links keep working.

Run:  python3 build.py
GitHub runs this automatically after every save in Pages CMS (.github/workflows/build.yml),
then commits the two pages back to main, which GitHub Pages publishes.
"""
from pathlib import Path
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).parent
env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True,
                  undefined=StrictUndefined, trim_blocks=False, keep_trailing_newline=True)
load = lambda name: yaml.safe_load((ROOT / "content" / name).read_text(encoding="utf-8"))

settings = load("settings.yml")
settings["site_url"] = settings["site_url"].rstrip("/")
UI = {"fi": {"lang_label": "Kieli / Language", "menu_label": "Valikko",
             "credit": "Sivuston toteutus:"},
      "en": {"lang_label": "Language / Kieli", "menu_label": "Menu",
             "credit": "Site by"}}
PAGES = [  # lang, output file, prefix to the site root, path for canonical, og locale
    ("en", "index.html", "", "", "en_GB"),
    ("fi", "fi/index.html", "../", "fi/", "fi_FI"),
]

for lang, out, base, path, locale in PAGES:
    html = env.get_template("page.html").render(
        c=load(f"{lang}.yml"), s=settings, ui=UI[lang], lang=lang,
        base=base, path=path, og_locale=locale)
    target = ROOT / out
    target.parent.mkdir(exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print("built", out)

# Old address /en/ (English used to live there) -> redirect to the new home of English.
(ROOT / "en").mkdir(exist_ok=True)
(ROOT / "en" / "index.html").write_text(
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
    f'<title>Launch Pad Finland ry</title><link rel="canonical" href="{settings["site_url"]}/">'
    '<meta http-equiv="refresh" content="0; url=../"></head>'
    '<body><a href="../">Launch Pad Finland ry</a></body></html>\n', encoding="utf-8")
print("built en/index.html (redirect)")

# --- sitemap.xml ------------------------------------------------------------
# Lists both language versions and declares them as translations of each other, so the
# two pages are read as one site in two languages rather than duplicate content.
from datetime import date
today = date.today().isoformat()
urls = "".join(
    f'  <url>\n'
    f'    <loc>{settings["site_url"]}/{path}</loc>\n'
    f'    <lastmod>{today}</lastmod>\n'
    f'    <xhtml:link rel="alternate" hreflang="en" href="{settings["site_url"]}/"/>\n'
    f'    <xhtml:link rel="alternate" hreflang="fi" href="{settings["site_url"]}/fi/"/>\n'
    f'    <xhtml:link rel="alternate" hreflang="x-default" href="{settings["site_url"]}/"/>\n'
    f'  </url>\n'
    for _, _, _, path, _ in PAGES
)
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
    '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    f'{urls}</urlset>\n', encoding="utf-8")
print("built sitemap.xml")

# --- robots.txt -------------------------------------------------------------
# Deliberately always allows crawling, even while hide_from_google is on: a search engine
# has to be able to FETCH a page to see its "noindex" tag. Blocking here instead would
# leave the page eligible to appear in results with no description.
(ROOT / "robots.txt").write_text(
    "User-agent: *\n"
    "Allow: /\n"
    f"\nSitemap: {settings['site_url']}/sitemap.xml\n", encoding="utf-8")
print("built robots.txt")
