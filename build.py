#!/usr/bin/env python3
"""Writes the site into docs/ from texts/ (en.py and it.py, the guides, the installer's screens), and its pictures from the two
panels' screenshots.

    python3 build.py <folder of DaemoxCP-web's docs> <folder of DaemoxCP-mail's docs>

Every page exists in English and in Italian, with the same shape: a text missing in one of them, or a command that differs, stops
the build.
Created by Pietro Giuseppe D'Amico.
"""
import datetime, hashlib, html, json, pathlib, re, runpy, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT, SITE = HERE / "docs", "https://daemoxcp.github.io"
LANGS = {"en": "", "it": "it/"}
PAGES = {"home": "", "web": "web/", "mail": "mail/", "install": "install/",
         "install-freebsd": "install/freebsd/", "install-web": "install/web/", "install-mail": "install/mail/"}
MENU = ["home", "web", "mail", "install"]
REPOS = {"web": "https://github.com/DaemoxCP/DaemoxCP-web", "mail": "https://github.com/DaemoxCP/DaemoxCP-mail"}
VERSIONS = HERE / "texts" / "versions.json"
GUIDES = ["freebsd", "web", "mail"]
DATES = HERE / "texts" / "dates.json"
MONTHS = {"en": "January February March April May June July August September October November December".split(),
          "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()}
TEXTS = {l: runpy.run_path(str(HERE / "texts" / (l + ".py"))) for l in LANGS}
SHOTS = {"web": ["home", "home-dark", "sites", "site", "files", "ftp", "php", "databases", "security", "updates", "server", "terminal-menu"],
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


def size(name):
    if name not in SIZES:
        r = subprocess.run(["magick", "identify", "-format", "%w %h", str(OUT / "images" / name)], capture_output=True, text=True, check=True)
        SIZES[name] = tuple(map(int, r.stdout.split()))
    return SIZES[name]


def shot(panel, name, lang, alt):
    f = f"{panel}-{name}-{lang}.webp"
    if not (OUT / "images" / f).exists(): return ""
    w, h = size(f)
    # On a phone a panel's page is too small to be read: touched, the picture opens in its own size.
    return f'<a class="shot" href="/images/{f}" title="{html.escape(TEXTS[lang]["COMMON"]["whole_picture"])}"><img src="/images/{f}" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy"></a>'


def themed(light, dark):
    """Two pictures, one for each theme: the style shows the right one, and the browser loads only that one."""
    return "".join(re.sub(r"^<(\w+) ", rf'<\1 data-on="{tone}" ', picture, count=1) for tone, picture in (("light", light), ("dark", dark)))


def home_shot(panel, lang, alt):
    """The home page's picture, in the reader's own theme."""
    return themed(shot(panel, "home", lang, alt), shot(panel, "home-dark", lang, alt))


def url(lang, page): return "/" + LANGS[lang] + PAGES[page]


def facts(rows, first, second, caption):
    body = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    return f'<table><caption class="hidden">{caption}</caption><thead><tr><th scope="col">{first}</th><th scope="col">{second}</th></tr></thead><tbody>{body}</tbody></table>'


def services(rows): return "<dl>" + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>"


def pairs(rows, tag="h3"): return "".join(f"<div><{tag}>{a}</{tag}><p>{b}</p></div>" for a, b in rows)


def steps(rows): return "<ol class=\"steps\">" + "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in rows) + "</ol>"


def logo(panel, cls="logo"):
    """The panel's logo, in the reader's own theme."""
    one = lambda tone: f'<img class="{cls}" src="/images/{panel}-logo-{tone}.svg" width="360" height="96" alt="DaemoxCP {panel.capitalize()}">'
    return themed(one("light"), one("dark"))


# ---- the guides: a small part of Markdown, only what they use ----

def blocks(lines):
    """The text's blocks: (kind, content). A list's item is made of blocks again."""
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip(): i += 1; continue
        if l.startswith("```"):
            end = lines.index("```", i + 1)
            out.append(("code", "\n".join(lines[i + 1:end]))); i = end + 1; continue
        if m := re.match(r"(##+) (.+?) \{#([a-z0-9-]+)\}$", l): out.append(("h%d" % len(m[1]), (m[2], m[3]))); i += 1; continue
        if m := re.match(r"!(note|warn) (.+)$", l): out.append((m[1], m[2])); i += 1; continue
        if m := re.match(r"@(screen|image) (\S+) \| (.+)$", l): out.append((m[1], (m[2], m[3]))); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([x.strip() for x in lines[i].strip().strip("|").split("|")]); i += 1
            assert all(len(r) == len(rows[0]) for r in rows), ("a table with rows of different lengths", rows)
            out.append(("table", [rows[0]] + rows[2:])); continue
        if m := re.match(r"(\d+\. |- )", l):
            kind, items = ("ol" if m[1][0].isdigit() else "ul"), []
            while i < len(lines) and (m := re.match(r"(\d+\. )" if kind == "ol" else r"(- )", lines[i])):
                w = len(m[1]); item = [lines[i][w:]]; i += 1
                while i < len(lines) and (lines[i].startswith(" " * w) or not lines[i].strip()):
                    item.append(lines[i][w:]); i += 1
                items.append(blocks(item))
            out.append((kind, items)); continue
        assert not re.match(r"[#!@>]", l), ("not understood", l)
        out.append(("p", l)); i += 1
    return out


def skeleton(bs):
    """What must be the same in every language: the blocks, the commands, the screens, the size of the tables."""
    out = []
    for kind, x in bs:
        if kind in ("ol", "ul"): out.append((kind, [skeleton(i) for i in x]))
        elif kind == "code": out.append((kind, re.sub(r"--lang (en|it)", "--lang", x)))
        elif kind == "table": out.append((kind, len(x), len(x[0])))
        elif kind.startswith("h"): out.append((kind, x[1]))
        elif kind in ("screen", "image"): out.append((kind, x[0]))
        else: out.append((kind, len(re.findall(r"`[^`]+`", x)), sorted(re.findall(r"\]\(([^)]+)\)", x.replace(".it.md", ".md")))))
    return out


def inline(s, lang):
    kept = []
    def keep(m): kept.append(f"<code>{html.escape(m[1])}</code>"); return f"\0{len(kept) - 1}\0"
    s = html.escape(re.sub(r"`([^`]+)`", keep, s), quote=False)
    def link(m):
        to = m[2]
        if to.startswith("page:"): page, mark, part = to[5:].partition("#"); to = url(lang, page) + mark + part
        return f'<a href="{html.escape(to)}">{m[1]}</a>'
    s = re.sub(r"\[([^]]+)\]\(([^)]+)\)", link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    assert "**" not in s and "`" not in s, s
    return re.sub("\0(\\d+)\0", lambda m: kept[int(m[1])], s)


def installer_screen(name, alt):
    """A window of FreeBSD's installer, as it is on the console: » and « enclose what is lit."""
    text = html.escape((HERE / "texts" / "screens" / (name + ".txt")).read_text().rstrip("\n"))
    return f'<div class="console"><pre role="img" aria-label="{html.escape(alt)}">{text.replace("»", "<b>").replace("«", "</b>")}</pre></div>'


def render(bs, lang):
    out = []
    for kind, x in bs:
        if kind == "p": out.append(f"<p>{inline(x, lang)}</p>")
        elif kind in ("h2", "h3"): out.append(f'<{kind} id="{x[1]}">{inline(x[0], lang)}</{kind}>')
        elif kind == "code": out.append(f'<pre class="command" tabindex="0"><code>{html.escape(x)}</code></pre>')
        elif kind in ("note", "warn"): out.append(f'<p class="{kind}">{inline(x, lang)}</p>')
        elif kind == "screen": out.append(installer_screen(*x))
        elif kind == "image":
            panel, name = x[0].split("-", 1)
            out.append(f'<div class="screen">{shot(panel, name, lang, x[1])}</div>')
        elif kind == "table":
            # On a narrow screen each row becomes a card (site.css): the roles keep it a table for who listens to it.
            head, rows = x[0], x[1:]
            plain = [html.escape(re.sub("[*`]", "", h)) for h in head]
            th = "".join(f'<th role="columnheader" scope="col">{inline(h, lang)}</th>' if h else '<td role="cell"></td>' for h in head)
            cell = lambda n, v: f'<td role="cell" data-label="{plain[n]}">{inline(v, lang)}</td>' if v else '<td role="cell" class="none"></td>'
            body = "".join('<tr role="row">' + f'<th role="rowheader" scope="row">{inline(r[0], lang)}</th>' + "".join(cell(n, v) for n, v in enumerate(r) if n) + "</tr>" for r in rows)
            out.append(f'<div class="table c{len(head)}"><table role="table"><thead role="rowgroup"><tr role="row">{th}</tr></thead><tbody role="rowgroup">{body}</tbody></table></div>')
        else:
            items = "".join("<li>" + (inline(i[0][1], lang) if len(i) == 1 and i[0][0] == "p" else render(i, lang)) + "</li>" for i in x)
            out.append(f"<{kind}>{items}</{kind}>")
    return "".join(out)


def read_guide(name, lang):
    head, text = (HERE / "texts" / "guides" / f"{name}.{lang}.md").read_text().split("\n\n", 1)
    g = dict(l.split(": ", 1) for l in head.split("\n"))
    lines = text.rstrip("\n").split("\n")
    assert lines[0].startswith("# ") and lines[2].startswith("> ")
    return g | {"h1": lines[0][2:], "lead": lines[2][2:], "blocks": blocks(lines[3:])}


# ---- when each guide was written, and when its words last changed ----

def dates_kept(today=None):
    """texts/dates.json, brought up to date: a guide whose words are not the ones of the last time was changed today. The date is
    never written by hand, so it cannot be forgotten; a new guide was written today."""
    today = today or datetime.date.today().isoformat()
    kept = json.loads(DATES.read_text()) if DATES.exists() else {}
    for l in LANGS:
        words = {"install-" + g: (HERE / "texts" / "guides" / f"{g}.{l}.md").read_text() for g in GUIDES}
        # The installer's windows are words of the guide that shows them.
        for page, text in words.items():
            words[page] = text + "".join((HERE / "texts" / "screens" / (n + ".txt")).read_text() for n in re.findall(r"(?m)^\s*@screen (\S+)", text))
        words["install"] = json.dumps(TEXTS[l]["INSTALL"], ensure_ascii=False, sort_keys=True)
        for page, text in words.items():
            d = kept.setdefault(page, {}).setdefault(l, {"written": today, "changed": today, "words": ""})
            now = hashlib.sha256(text.encode()).hexdigest()
            if d["words"] and d["words"] != now: d["changed"] = today
            d["words"] = now
    DATES.write_text(json.dumps(kept, indent=1, sort_keys=True) + "\n")
    return kept


def day(iso, lang):
    d = datetime.date.fromisoformat(iso)
    return f'{"1°" if d.day == 1 and lang == "it" else d.day} {MONTHS[lang][d.month - 1]} {d.year}'


def dated(lang, c, name):
    """Both dates, in words; how long ago the last change was is added by dates.js, on the reader's own clock."""
    d = DATED[name][lang]
    one = lambda k, more="": f'<span>{c[k]}: <time datetime="{d[k]}"{more}>{day(d[k], lang)}</time></span>'
    return f'<p class="dates">{one("written")} {one("changed", " data-ago")}</p>'


def article(lang, name, title, description):
    """The same dates for the search engines."""
    d = DATED[name][lang]
    return {"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": description, "url": SITE + url(lang, name),
            "inLanguage": lang, "datePublished": d["written"], "dateModified": d["changed"], "author": {"@type": "Person", "name": "Pietro Giuseppe D'Amico"}}


def guide_page(lang, c, name):
    g = GUIDE[lang][name]
    toc = "".join(f'<li><a href="#{x[1]}">{inline(x[0], lang)}</a></li>' for k, x in g["blocks"] if k == "h2")
    mark = logo(name) if name != "freebsd" else ""
    return f'''<section class="first"><div class="wide">
<p class="crumb"><a href="{url(lang, "install")}">{c["install"]}</a></p>
{mark}<h1>{g["h1"]}</h1>
<p class="lead">{g["lead"]}</p>
{dated(lang, c, "install-" + name)}
</div></section>
<div class="wide guide">
<nav class="toc" aria-label="{c["toc"]}"><h2>{c["toc"]}</h2><ul>{toc}</ul></nav>
<article class="text">{render(g["blocks"], lang)}</article>
</div>'''


def home(lang, t, c):
    p = t["HOME"]
    server = lambda panel, rows, go: f'''<article class="server">
<h3><span class="host">{panel}1.example.net</span> <img class="logo" src="/images/{panel}-logo-dark.svg" width="360" height="96" alt="{c[panel]}"></h3>
{services(rows)}
<p class="ends"><a class="go" href="{url(lang, panel)}">{go}</a> <a class="go" href="{url(lang, "install-" + panel)}">{p["install_go"]} {c[panel]}</a> <a class="version" href="{REPOS[panel]}/releases/latest">{c["version"]} {VERSION[panel]}</a></p>
</article>'''
    look = "".join(f'<figure>{home_shot(panel, lang, t[panel.upper() + "_PAGE"]["alt"])}<figcaption>{c[panel]}</figcaption></figure>' for panel in ("web", "mail"))
    return f'''<section class="first"><div class="wide">
<div class="hero"><div><h1>{p["h1"]}</h1>
<p class="lead">{p["lead"]}</p>
<p class="actions"><a class="button" href="{url(lang, "install")}">{p["start"]}</a> <a href="#look">{c["screenshots"]}</a> <a href="https://github.com/DaemoxCP">{c["source"]}</a></p></div><img src="/images/daemoxcp-mark.svg" width="64" height="64" alt="{c["logo"]}"></div>
<h2>{p["servers"]}</h2>
<p>{p["servers_lead"]}</p>
<div class="rack">{server("web", p["web_services"], p["web_go"])}{server("mail", p["mail_services"], p["mail_go"])}</div>
</div></section>
<section class="tinted" id="look"><div class="wide">
<h2>{c["screenshots"]}</h2>
<div class="gallery">{look}</div>
</div></section>
<section><div class="wide beside">
<div><h2>{p["quick"]}</h2>
<ol class="plain">{"".join(f"<li>{x}</li>" for x in p["quick_items"])}</ol>
<p class="actions"><a class="button" href="{url(lang, "install")}">{p["quick_go"]}</a></p></div>
<div class="screen">{shot("web", "terminal-menu", lang, t["WEB_PAGE"]["menu_alt"])}</div>
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["how"]}</h2>
<div class="pairs">{pairs(p["how_items"])}</div>
</div></section>
<section><div class="wide">
<h2>{p["update"]}</h2>
<p>{p["update_lead"]}</p>
{steps(p["update_steps"])}
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["faq"]}</h2>
<div class="pairs">{pairs(p["faq_items"])}</div>
</div></section>'''


def panel_page(lang, t, c, panel):
    p, repo = t[panel.upper() + "_PAGE"], t[panel.upper()]
    readme = repo + ("/blob/main/README.it.md" if lang == "it" else "#readme")
    groups = "".join(f"<div><h2>{a}</h2><ul>" + "".join(f"<li>{x}</li>" for x in b) + "</ul></div>" for a, b in p["groups"])
    gallery = "".join(f"<figure>{img}<figcaption>{cap}</figcaption></figure>" for n, cap in p["shots"] if (img := shot(panel, n, lang, cap)))
    return f'''<section class="first"><div class="wide">
{logo(panel, "logo big")}
<h1>{p["h1"]}</h1>
<p class="lead">{p["lead"]}</p>
<p class="actions"><a class="button" href="{url(lang, "install-" + panel)}">{c["how_install"]}</a> <a href="{repo}/releases/latest">{c["releases"]} {VERSION[panel]}</a> <a href="{readme}">{c["readme"]}</a> <a href="{repo}">{c["source"]}</a></p>
<div class="screen">{home_shot(panel, lang, p["alt"])}</div>
</div></section>
<section><div class="wide groups">{groups}</div></section>
<section class="tinted"><div class="wide">
<h2>{c["screenshots"]}</h2>
<div class="gallery">{gallery}</div>
</div></section>
<section><div class="wide two">
<div><h2>{c["runs"]}</h2>{facts(p["runs_rows"], c["runs_what"], c["runs_who"], c["runs"])}<p class="under">{p["runs_note"]}</p></div>
<div><h2>{c["needs"]}</h2>{facts(p["needs_rows"], c["needs_what"], c["needs_how"], c["needs"])}</div>
</div></section>'''


def install(lang, t, c):
    p = t["INSTALL"]
    card = lambda key, title, text: f'''<li><h3><a href="{url(lang, key)}">{title}</a></h3><p>{text}</p></li>'''
    return f'''<section class="first"><div class="wide">
<h1>{p["h1"]}</h1>
<p class="lead">{p["lead"]}</p>
{dated(lang, c, "install")}
<h2>{p["guides"]}</h2>
<ul class="cards">{"".join(card(*x) for x in p["guide_items"])}</ul>
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["before"]}</h2>
<div class="pairs">{pairs(p["before_items"])}</div>
</div></section>
<section><div class="wide">
<h2>{p["way"]}</h2>
{facts(p["way_rows"], p["way_who"], p["way_what"], p["way"])}
<p class="under">{p["way_note"]}</p>
</div></section>
<section class="tinted"><div class="wide">
<h2>{p["steps"]}</h2>
{steps(p["steps_items"])}
</div></section>
<section><div class="wide">
<h2>{p["wrong"]}</h2>
<p>{p["wrong_text"]}</p>
<pre class="command" tabindex="0"><code>cd /home/panel &amp;&amp; java -jar daemoxcp-web.jar --check --lang {lang}</code></pre>
<pre class="command" tabindex="0"><code>cd /home/panel &amp;&amp; java -jar daemoxcp-mail.jar --check --lang {lang}</code></pre>
</div></section>'''


def software(lang, t, panel):
    p = t[panel.upper() + "_PAGE"]
    return {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "DaemoxCP " + panel.capitalize(), "description": p["description"],
            "url": SITE + url(lang, panel), "applicationCategory": "DeveloperApplication", "operatingSystem": "FreeBSD 15.1 or later",
            "license": "https://www.gnu.org/licenses/agpl-3.0.html", "downloadUrl": t[panel.upper()] + "/releases/latest", "inLanguage": list(LANGS),
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "author": {"@type": "Person", "name": "Pietro Giuseppe D'Amico"}}


def project():
    """The project and its logo, for the search engines."""
    return {"@context": "https://schema.org", "@type": "Organization", "name": "DaemoxCP", "url": SITE + "/", "logo": SITE + "/images/daemoxcp-icon.png",
            "sameAs": ["https://github.com/DaemoxCP"], "founder": {"@type": "Person", "name": "Pietro Giuseppe D'Amico"}}


def page(lang, name, body, title, description, data=None, missing=False):
    t = TEXTS[lang]
    c = t["COMMON"]
    nav = "".join(('<li class="long">' if k == "home" else "<li>") + f'<a href="{url(lang, k)}"' + (' aria-current="page"' if k == name else ' aria-current="true"' if k == "install" and name.startswith("install-") else "") + f">{label(c, k)}</a></li>" for k in MENU) + f'<li><a href="#donations">{c["support"]}</a></li>'
    pages = "".join(f'<li><a href="{url(lang, k)}">{c[k]}</a></li>' for k in MENU) + "".join(f'<li><a href="{url(lang, "install-" + g)}">{GUIDE[lang][g]["name"]}</a></li>' for g in GUIDES)
    links = "" if missing else f'<link rel="canonical" href="{SITE}{url(lang, name)}">\n' + "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE}{url(l, name)}">\n' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", name)}">\n'
    # The picture shown when a page is shared: a PNG, because not every program that shows it reads WebP or SVG.
    share = f"{SITE}/images/{name.removeprefix('install-') if name.endswith(('web', 'mail')) else 'daemoxcp'}-share.png"
    # The same globe as the panels: the language in use, and the list of them all, each with its own name for itself.
    langs = "".join(f'<li><a href="{url(l, name if not missing else "home")}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if l == lang else "") + f'>{TEXTS[l]["COMMON"]["name"]}</a></li>' for l in LANGS)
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
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<script src="/assets/theme.js"></script>
<script src="/assets/langs.js" defer></script>{chr(10) + '<script src="/assets/dates.js" defer></script>' if name in DATED and not missing else ''}
<link rel="stylesheet" href="/assets/site.css">
{ld}</head>
<body>
<a class="skip" href="#content">{c["skip"]}</a>
<header><div class="wide">
<a class="name" href="{url(lang, 'home')}"><img src="/images/daemoxcp-mark.svg" width="64" height="64" alt=""><b>Daemox<span>CP</span></b></a>
<nav aria-label="{c["menu"]}"><ul>{nav}</ul></nav>
<a class="hub" href="https://github.com/DaemoxCP">GitHub</a>
<button type="button" class="theme" data-dark="{c["to_dark"]}" data-light="{c["to_light"]}" hidden><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path data-on="light" d="M20 14.6A8.2 8.2 0 0 1 9.4 4 8.3 8.3 0 1 0 20 14.6Z"/><g data-on="dark"><circle cx="12" cy="12" r="4.4"/><path d="M12 1.8v3M12 19.2v3M1.8 12h3M19.2 12h3M4.8 4.8l2.1 2.1M17.1 17.1l2.1 2.1M19.2 4.8l-2.1 2.1M6.9 17.1l-2.1 2.1"/></g></svg></button>
<details class="langs"><summary aria-label="{c["language"]}: {c["name"]}" title="{c["language"]}"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/><ellipse cx="12" cy="12" rx="4.1" ry="9.2"/><path d="M3.6 8.8h16.8M3.6 15.2h16.8"/></svg><span class="long">{c["name"]}</span><span class="short">{lang.upper()}</span></summary>
<ul>{langs}</ul></details>
</div></header>
<main id="content" tabindex="-1">
{body}
</main>
<section class="donations" id="donations" tabindex="-1"><div class="wide">
<h2>{c["support"]}</h2>
<p>{c["donations"]}</p>
<ul><li><a class="button" href="https://buymeacoffee.com/pietrogdamico">{c["coffee"]}</a></li>
<li><a class="button" href="https://www.paypal.com/paypalme/pietrogdamico28">PayPal</a></li>
<li><a class="button" href="https://www.patreon.com/cw/pietrogdamico">Patreon</a></li></ul>
</div></section>
<footer><div class="wide">
<div class="columns">
<div><h2>{c["footer_pages"]}</h2><ul>{pages}</ul></div>
<div><h2>{c["footer_code"]}</h2><ul>
<li><a href="https://github.com/DaemoxCP">DaemoxCP</a></li><li><a href="{t["WEB"]}">DaemoxCP-web</a></li><li><a href="{t["MAIL"]}">DaemoxCP-mail</a></li></ul></div>
<div><h2>{c["footer_help"]}</h2><ul>
<li><a href="https://t.me/DaemoxCP">{c["news"]}</a></li><li><a href="https://t.me/DaemoxCPchat">{c["chat"]}</a></li>
<li><a href="{t["WEB"]}/issues">{c["issues"]}: Web</a></li><li><a href="{t["MAIL"]}/issues">{c["issues"]}: Mail</a></li>
<li><a href="{t["WEB"]}/releases">{c["changes"]}: Web</a></li><li><a href="{t["MAIL"]}/releases">{c["changes"]}: Mail</a></li></ul></div>
</div>
<p>{c["licence"]}. <strong>Created by Pietro Giuseppe D'Amico.</strong></p>
<p class="small">{c["marks"]} <a href="{t["WEB"]}/blob/main/TRADEMARKS.md">{c["marks_link"]}</a>.</p>
</div></footer>
</body>
</html>
'''


def label(c, k):
    """A menu's name: on a phone "Web" and "Mail" are enough, next to the project's own name."""
    return c[k].replace("DaemoxCP ", '<span class="long">DaemoxCP </span>')


def crumbs(lang, name):
    """Where the page stands, for the search engines: the installation, then this guide."""
    c = TEXTS[lang]["COMMON"]
    at = [("DaemoxCP", "home"), (c["install"], "install"), (GUIDE[lang][name]["name"], "install-" + name)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": a, "item": SITE + url(lang, k)} for n, (a, k) in enumerate(at)]}


GOOGLE = "google78e88de56b49bd2b.html"
VERSION = json.loads(VERSIONS.read_text()) if VERSIONS.exists() else {}
GUIDE = {l: {g: read_guide(g, l) for g in GUIDES} for l in LANGS}


DATED = dates_kept()


def missing_page():
    en, it = TEXTS["en"]["COMMON"], TEXTS["it"]["COMMON"]
    body = f'<section class="first"><div class="wide"><h1>{en["missing_title"]}</h1><p class="lead">{en["missing"]}</p><p class="lead" lang="it">{it["missing"]}</p></div></section>'
    return page("en", "home", body, en["missing_title"] + " - DaemoxCP", en["missing"], missing=True).replace(' aria-current="page"', "")


def main():
    assert shape({k: v for k, v in TEXTS["en"].items() if k.isupper()}) == shape({k: v for k, v in TEXTS["it"].items() if k.isupper()}), "the two languages differ in shape"
    for g in GUIDES:
        a, b = (skeleton(GUIDE[l][g]["blocks"]) for l in LANGS)
        for x, y in zip(a, b): assert x == y, ("the two languages differ in the guide " + g, x, y)
        assert len(a) == len(b), ("the two languages differ in length", g)
    (OUT / "images").mkdir(parents=True, exist_ok=True)
    if len(sys.argv) == 3:
        docs = [pathlib.Path(a).expanduser() for a in sys.argv[1:]]
        pictures(*docs)
        VERSION.update({p: re.search(r"<artifactId>daemoxcp-\w+</artifactId>.*?<version>([\d.]+)</version>", (d.parent / "pom.xml").read_text(), re.S)[1] for p, d in zip(REPOS, docs)})
        VERSIONS.write_text(json.dumps(VERSION) + "\n")
    for lang, t in TEXTS.items():
        c = t["COMMON"]
        made = {"home": (home(lang, t, c), t["HOME"], [project(), software(lang, t, "web"), software(lang, t, "mail")]),
                "web": (panel_page(lang, t, c, "web"), t["WEB_PAGE"], [software(lang, t, "web")]),
                "mail": (panel_page(lang, t, c, "mail"), t["MAIL_PAGE"], [software(lang, t, "mail")]),
                "install": (install(lang, t, c), t["INSTALL"], [article(lang, "install", t["INSTALL"]["title"], t["INSTALL"]["description"])])}
        for g in GUIDES: made["install-" + g] = (guide_page(lang, c, g), GUIDE[lang][g], [crumbs(lang, g), article(lang, "install-" + g, GUIDE[lang][g]["title"], GUIDE[lang][g]["description"])])
        for name, (body, p, data) in made.items():
            f = OUT / LANGS[lang] / PAGES[name] / "index.html"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(page(lang, name, body, p["title"], p["description"], data))
    (OUT / "404.html").write_text(missing_page())
    last = lambda p, l: f'<lastmod>{DATED[p][l]["changed"]}</lastmod>' if p in DATED else ""
    urls = "".join("<url><loc>%s</loc>%s%s</url>\n" % (SITE + url(l, p), last(p, l), "".join(f'<xhtml:link rel="alternate" hreflang="{o}" href="{SITE}{url(o, p)}"/>' for o in LANGS)) for p in PAGES for l in LANGS)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / ".nojekyll").write_text("")
    # Google Search Console asks for this file to know whose site it is, and looks for it again from time to time: it stays.
    (OUT / GOOGLE).write_text(f"google-site-verification: {GOOGLE}")


main()
