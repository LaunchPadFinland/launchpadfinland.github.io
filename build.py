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
UI = {"fi": {"lang_label": "Kieli / Language", "menu_label": "Valikko"},
      "en": {"lang_label": "Language / Kieli", "menu_label": "Menu"}}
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
