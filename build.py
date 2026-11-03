"""Builds index.html (Finnish) and en/index.html (English) from content/*.yml.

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
    ("fi", "index.html", "", "", "fi_FI"),
    ("en", "en/index.html", "../", "en/", "en_GB"),
]

for lang, out, base, path, locale in PAGES:
    html = env.get_template("page.html").render(
        c=load(f"{lang}.yml"), s=settings, ui=UI[lang], lang=lang,
        base=base, path=path, og_locale=locale)
    target = ROOT / out
    target.parent.mkdir(exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print("built", out)
