#!/usr/bin/env python3
"""Writes the site into docs/ from texts/en.py and texts/it.py, and its pictures from the two panels' screenshots.

    python3 build.py <folder of DaemoxCP-web's docs> <folder of DaemoxCP-mail's docs>

Every page exists in English and in Italian, with the same shape: a text missing in one of them stops the build.
Created by Pietro Giuseppe D'Amico.
"""
import html, json, pathlib, runpy, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT, SITE = HERE / "docs", "https://daemoxcp.github.io"
LANGS = {"en": "", "it": "it/"}
PAGES = {"home": "", "web": "web/", "mail": "mail/", "install": "install/"}
TEXTS = {l: runpy.run_path(str(HERE / "texts" / (l + ".py"))) for l in LANGS}
SHOTS = {"web": ["home", "home-dark", "sites", "site", "files", "php", "databases", "updates"],
         "mail": ["home", "home-dark", "domains", "mailboxes", "dns", "security", "updates"]}
SIZES = {}


def shape(x):
    if isinstance(x, dict): return {k: shape(v) for k, v in x.items() if not k.startswith("__")}
    if isinstance(x, (list, tuple)): return [shape(v) for v in x]
    return isinstance(x, str)


def pictures(web, mail):
    for panel, root in (("web", web), ("mail", mail)):
        for lang in LANGS:
            for name in SHOTS[panel]:
                src = root / "screenshots" / lang / (name + ".png")
                if not src.exists():
                    print("picture missing:", src)
                    continue
                to = OUT / "images" / f"{panel}-{name}-{lang}.webp"
                subprocess.run(["cwebp", "-quiet", "-near_lossless", "60", str(src), "-o", str(to)], check=True)
        for tone in ("light", "dark"):
            shutil.copyfile(root / "images" / f"daemoxcp-{panel}-logo-{tone}.svg", OUT / "images" / f"{panel}-logo-{tone}.svg")
    # The picture shown when a page is shared: a PNG, because not every program that shows it reads WebP.
    for panel, root in (("web", web), ("mail", mail)):
        shutil.copyfile(root / "screenshots" / "en" / "home.png", OUT / "images" / f"{panel}-share.png")


def size(name):
    if name not in SIZES:
        r = subprocess.run(["magick", "identify", "-format", "%w %h", str(OUT / "images" / name)], capture_output=True, text=True, check=True)
        SIZES[name] = tuple(map(int, r.stdout.split()))
    return SIZES[name]


def shot(panel, name, lang, alt, eager=False):
    f = f"{panel}-{name}-{lang}.webp"
    if not (OUT / "images" / f).exists(): return ""
    w, h = size(f)
    return f'<img src="/images/{f}" width="{w}" height="{h}" alt="{html.escape(alt)}"' + (' fetchpriority="high">' if eager else ' loading="lazy">')


def home_shot(panel, lang, alt, eager=False):
    """The home page's picture, in the reader's own theme."""
    dark = OUT / "images" / f"{panel}-home-dark-{lang}.webp"
    img = shot(panel, "home", lang, alt, eager)
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="/images/{dark.name}">{img}</picture>' if dark.exists() else img


def url(lang, page): return "/" + LANGS[lang] + PAGES[page]


def facts(rows, first, second, caption):
    body = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    return f'<table><caption class="hidden">{caption}</caption><thead><tr><th scope="col">{first}</th><th scope="col">{second}</th></tr></thead><tbody>{body}</tbody></table>'


def services(rows): return "<dl>" + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>"


def pairs(rows, tag="h3"): return "".join(f"<div><{tag}>{a}</{tag}><p>{b}</p></div>" for a, b in rows)


def steps(rows): return "<ol class=\"steps\">" + "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in rows) + "</ol>"


def home(lang, t, c):
    p = t["HOME"]
    server = lambda panel, rows, go: f'''<article class="server">
<h3><span class="host">{panel}1.example.net</span> {c[panel]}</h3>
{services(rows)}
<p><a class="go" href="{url(lang, panel)}">{go}</a></p>
</article>'''
    look = "".join(f'<figure>{home_shot(panel, lang, t[panel.upper() + "_PAGE"]["alt"])}<figcaption>{c[panel]}</figcaption></figure>' for panel in ("web", "mail"))
    return f'''<section class="first"><div class="wide">
<h1>{p["h1"]}</h1>
<p class="lead">{p["lead"]}</p>
<h2>{p["servers"]}</h2>
<p>{p["servers_lead"]}</p>
<div class="rack">{server("web", p["web_services"], p["web_go"])}{server("mail", p["mail_services"], p["mail_go"])}</div>
</div></section>
<section class="tinted"><div class="wide">
<h2>{c["screenshots"]}</h2>
<div class="gallery">{look}</div>
</div></section>
<section><div class="wide">
<h2>{p["how"]}</h2>
<div class="pairs">{pairs(p["how_items"])}</div>
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["update"]}</h2>
<p>{p["update_lead"]}</p>
{steps(p["update_steps"])}
</div></section>
<section><div class="wide">
<h2>{p["faq"]}</h2>
<div class="pairs">{pairs(p["faq_items"])}</div>
</div></section>'''


def panel_page(lang, t, c, panel):
    p, repo = t[panel.upper() + "_PAGE"], t[panel.upper()]
    guide = repo + ("/blob/main/README.it.md#installazione" if lang == "it" else "#installation")
    groups = "".join(f"<div><h2>{a}</h2><ul>" + "".join(f"<li>{x}</li>" for x in b) + "</ul></div>" for a, b in p["groups"])
    gallery = "".join(f"<figure>{img}<figcaption>{cap}</figcaption></figure>" for n, cap in p["shots"] if (img := shot(panel, n, lang, cap)))
    return f'''<section class="first"><div class="wide">
<h1>{p["h1"]}</h1>
<p class="lead">{p["lead"]}</p>
<p class="actions"><a class="button" href="{guide}">{c["readme"]}</a> <a href="{repo}/releases/latest">{c["releases"]}</a> <a href="{repo}">{c["source"]}</a></p>
<div class="screen">{home_shot(panel, lang, p["alt"], True)}</div>
</div></section>
<section><div class="wide groups">{groups}</div></section>
<section class="tinted"><div class="wide">
<h2>{c["screenshots"]}</h2>
<div class="gallery">{gallery}</div>
</div></section>
<section><div class="wide two">
<div><h2>{c["runs"]}</h2>{facts(p["runs_rows"], c["runs_what"], c["runs_who"], c["runs"])}</div>
<div><h2>{c["needs"]}</h2>{facts(p["needs_rows"], c["needs_what"], c["needs_how"], c["needs"])}</div>
</div></section>'''


def install(lang, t, c):
    p = t["INSTALL"]
    at = lambda repo: repo + ("/blob/main/README.it.md#installazione" if lang == "it" else "#installation")
    return f'''<section class="first"><div class="wide">
<h1>{p["h1"]}</h1>
<p class="lead">{p["lead"]}</p>
<p class="actions"><a class="button" href="{at(t["WEB"])}">{p["web_guide"]}</a> <a class="button" href="{at(t["MAIL"])}">{p["mail_guide"]}</a></p>
</div></section>
<section><div class="wide">
<h2>{p["before"]}</h2>
<div class="pairs">{pairs(p["before_items"])}</div>
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["way"]}</h2>
{facts(p["way_rows"], p["way_who"], p["way_what"], p["way"])}
</div></section>
<section><div class="wide">
<h2>{p["steps"]}</h2>
{steps(p["steps_items"])}
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["wrong"]}</h2>
<p>{p["wrong_text"]}</p>
<pre tabindex="0"><code>cd /home/panel && java -jar daemoxcp-web.jar --check
cd /home/panel && java -jar daemoxcp-mail.jar --check</code></pre>
</div></section>'''


def software(lang, t, panel):
    p = t[panel.upper() + "_PAGE"]
    return {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "DaemoxCP " + panel.capitalize(), "description": p["description"],
            "url": SITE + url(lang, panel), "applicationCategory": "DeveloperApplication", "operatingSystem": "FreeBSD 15.1 or later",
            "license": "https://www.gnu.org/licenses/agpl-3.0.html", "downloadUrl": t[panel.upper()] + "/releases/latest", "inLanguage": list(LANGS),
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "author": {"@type": "Person", "name": "Pietro Giuseppe D'Amico"}}


def page(lang, name, body, title, description, data=None, missing=False):
    t, other = TEXTS[lang], "it" if lang == "en" else "en"
    c = t["COMMON"]
    nav = "".join(f'<li><a href="{url(lang, k)}"' + (' aria-current="page"' if k == name else "") + f">{c[k]}</a></li>" for k in PAGES)
    links = "" if missing else f'<link rel="canonical" href="{SITE}{url(lang, name)}">\n' + "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE}{url(l, name)}">\n' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", name)}">\n'
    share = f"{SITE}/images/{'mail' if name == 'mail' else 'web'}-share.png"
    to_other = url(other, name if not missing else "home")
    ld = "".join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>\n' for d in (data or []))
    e = html.escape
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{'<meta name="robots" content="noindex">' if missing else ''}
{links}<meta property="og:type" content="website">
<meta property="og:site_name" content="DaemoxCP">
<meta property="og:locale" content="{'it_IT' if lang == 'it' else 'en_GB'}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{SITE}{url(lang, name)}">
<meta property="og:image" content="{share}">
<meta name="twitter:card" content="summary_large_image">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
{ld}</head>
<body>
<a class="skip" href="#content">{c["skip"]}</a>
<header><div class="wide">
<a class="name" href="{url(lang, 'home')}">Daemox<span>CP</span></a>
<nav aria-label="{c["menu"]}"><ul>{nav}</ul></nav>
<a class="lang" href="{to_other}" hreflang="{other}" lang="{other}" title="{c["other_title"]}">{c["other"]}</a>
</div></header>
<main id="content" tabindex="-1">
{body}
</main>
<footer><div class="wide">
<div class="columns">
<div><h2>{c["footer_pages"]}</h2><ul>{nav.replace(' aria-current="page"', '')}</ul></div>
<div><h2>{c["footer_code"]}</h2><ul>
<li><a href="{t["WEB"]}">DaemoxCP-web</a></li><li><a href="{t["MAIL"]}">DaemoxCP-mail</a></li>
<li><a href="{t["WEB"]}/issues">{c["issues"]}: Web</a></li><li><a href="{t["MAIL"]}/issues">{c["issues"]}: Mail</a></li></ul></div>
<div><h2>{c["footer_support"]}</h2><p>{c["donations"]}</p><ul>
<li><a href="https://buymeacoffee.com/pietrogdamico">{c["coffee"]}</a></li>
<li><a href="https://www.paypal.com/paypalme/pietrogdamico28">PayPal</a></li>
<li><a href="https://www.patreon.com/cw/pietrogdamico">Patreon</a></li></ul></div>
</div>
<p>{c["licence"]}. <strong>Created by Pietro Giuseppe D'Amico.</strong></p>
<p class="small">{c["marks"]} <a href="{t["WEB"]}/blob/main/TRADEMARKS.md">{c["marks_link"]}</a>.</p>
</div></footer>
</body>
</html>
'''


def missing_page():
    en, it = TEXTS["en"]["COMMON"], TEXTS["it"]["COMMON"]
    body = f'<section class="first"><div class="wide"><h1>{en["missing_title"]}</h1><p class="lead">{en["missing"]}</p><p class="lead" lang="it">{it["missing"]}</p></div></section>'
    return page("en", "home", body, en["missing_title"] + " - DaemoxCP", en["missing"], missing=True).replace(' aria-current="page"', "")


def main():
    assert shape({k: v for k, v in TEXTS["en"].items() if k.isupper()}) == shape({k: v for k, v in TEXTS["it"].items() if k.isupper()}), "the two languages differ in shape"
    (OUT / "images").mkdir(parents=True, exist_ok=True)
    if len(sys.argv) == 3: pictures(pathlib.Path(sys.argv[1]).expanduser(), pathlib.Path(sys.argv[2]).expanduser())
    for lang, t in TEXTS.items():
        c = t["COMMON"]
        made = {"home": (home(lang, t, c), t["HOME"], [software(lang, t, "web"), software(lang, t, "mail")]),
                "web": (panel_page(lang, t, c, "web"), t["WEB_PAGE"], [software(lang, t, "web")]),
                "mail": (panel_page(lang, t, c, "mail"), t["MAIL_PAGE"], [software(lang, t, "mail")]),
                "install": (install(lang, t, c), t["INSTALL"], None)}
        for name, (body, p, data) in made.items():
            f = OUT / LANGS[lang] / PAGES[name] / "index.html"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(page(lang, name, body, p["title"], p["description"], data))
    (OUT / "404.html").write_text(missing_page())
    urls = "".join("<url><loc>%s</loc>%s</url>\n" % (SITE + url(l, p), "".join(f'<xhtml:link rel="alternate" hreflang="{o}" href="{SITE}{url(o, p)}"/>' for o in LANGS)) for p in PAGES for l in LANGS)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / ".nojekyll").write_text("")


main()
