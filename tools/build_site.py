#!/usr/bin/env python3
"""Build the Turkish formula library website (static HTML) from site/formulas/*.json.

    python3 tools/build_site.py            # writes _site/
    python3 tools/build_site.py --check    # validate the data only, write nothing

Each entry is one JSON file per Reel: site/formulas/<YYYY-MM-DD>-<slug>.json (see site/README.md).
Formulas are written ONCE in English Excel syntax ("en"); the build derives the other two variants:
  - Turkish Excel: Turkish function names (site/functions.json) and ";" between arguments
  - Google E-Tablolar, Türkiye locale: English names with ";"
A function missing from site/functions.json fails the build, so every Turkish name is looked up
and verified before it goes on the site.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "_site"
BASE_URL = "https://sguven.github.io/cellbycell1-media/"
INSTAGRAM = "https://www.instagram.com/cellbycell1/"

CATEGORIES = {  # data value -> (label, emoji)
    "formula": ("Formül", "🧮"),
    "cleaning": ("Veri temizliği", "🧹"),
    "shortcut": ("Kısayol", "⌨️"),
    "visual": ("Görsel", "🎨"),
    "wow": ("İleri seviye", "🚀"),
    "ai": ("Yapay zekâ", "🤖"),
}
KINDS = {"formula", "shortcut", "menu", "text"}
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
          "Kasım", "Aralık"]

FUNCS = json.loads((SITE / "functions.json").read_text(encoding="utf-8"))
FUNC_MAP = {k: v["tr"] for k, v in FUNCS.items() if not k.startswith("_")}

TOKEN = re.compile(r'"[^"]*"|[A-Za-z_][A-Za-z0-9_.]*|\d+\.\d+|.', re.S)
CELL_REF = re.compile(r"^\$?[A-Z]{1,3}\$?\d+$")


class BuildError(Exception):
    pass


def localize(formula, turkish_names, where):
    """English Excel formula -> ';'-separated formula, optionally with Turkish function names."""
    out = []
    depth_brace = 0
    for tok in TOKEN.findall(formula):
        if tok.startswith('"'):
            out.append(tok)
        elif tok == "{":
            depth_brace += 1
            out.append(tok)
        elif tok == "}":
            depth_brace -= 1
            out.append(tok)
        elif tok == ",":
            if depth_brace:
                # array constant {..}: in comma-decimal locales E-Tablolar separates columns with "\\"
                if turkish_names:
                    raise BuildError(f"{where}: array constants need an explicit 'tr' formula")
                out.append("\\")
            else:
                out.append(";")
        elif re.fullmatch(r"\d+\.\d+", tok):
            out.append(tok.replace(".", ","))
        elif re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", tok) and tok.upper() == tok and not CELL_REF.match(tok):
            if not turkish_names:
                out.append(tok)
            elif tok in FUNC_MAP:
                out.append(FUNC_MAP[tok])
            elif re.fullmatch(r"[A-Z]{1,3}", tok):  # whole-column refs like B:B
                out.append(tok)
            else:
                raise BuildError(f"{where}: no verified Turkish name for {tok} in site/functions.json")
        else:
            out.append(tok)
    return "".join(out)


def functions_used(formula):
    names = []
    for tok in TOKEN.findall(formula):
        if tok in FUNC_MAP and tok not in ("TRUE", "FALSE") and tok not in names:
            names.append(tok)
    return names


def load_entries():
    entries = []
    for path in sorted((SITE / "formulas").glob("*.json")):
        where = path.relative_to(ROOT)
        try:
            e = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise BuildError(f"{where}: invalid JSON ({exc})")
        for key in ("slug", "date", "category", "title", "summary", "items"):
            if not e.get(key):
                raise BuildError(f"{where}: missing '{key}'")
        if path.stem != f"{e['date']}-{e['slug']}":
            raise BuildError(f"{where}: file name must be <date>-<slug>.json")
        if e["category"] not in CATEGORIES:
            raise BuildError(f"{where}: category must be one of {sorted(CATEGORIES)}")
        fnames = []
        for i, it in enumerate(e["items"]):
            kind = it.get("kind", "formula")
            if kind not in KINDS:
                raise BuildError(f"{where}: items[{i}].kind must be one of {sorted(KINDS)}")
            it["kind"] = kind
            if kind == "formula":
                if "en" not in it:
                    raise BuildError(f"{where}: items[{i}] needs 'en' (English Excel syntax)")
                app = it.get("app", "both")  # both | excel | sheets
                it["app"] = app
                it["sheets"] = None if app == "excel" else localize(it["en"], False, where)
                if app == "sheets":
                    it["tr"] = None
                else:
                    it["tr"] = it.get("tr") or localize(it["en"], True, where)
                for f in functions_used(it["en"]):
                    if f not in fnames:
                        fnames.append(f)
            elif not it.get("text"):
                raise BuildError(f"{where}: items[{i}] ({kind}) needs 'text'")
        e["functions"] = [(FUNC_MAP[f], f) for f in fnames]
        ex = e.get("example")
        if ex:
            width = len(ex["headers"])
            for r in ex["rows"]:
                if len(r) != width:
                    raise BuildError(f"{where}: example row {r} has {len(r)} cells, expected {width}")
        entries.append(e)
    slugs = [e["slug"] for e in entries]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        raise BuildError(f"duplicate slugs: {sorted(dupes)}")
    entries.sort(key=lambda e: (e["date"], e["slug"]), reverse=True)
    return entries


# ---------------------------------------------------------------- HTML

def esc(s):
    return html.escape(str(s), quote=True)


def inline(s):
    """Escape, then render `code` spans and **bold**."""
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s


def tr_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def page(title, description, body, rel, canonical, extra_head=""):
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}style.css">
{extra_head}</head>
<body>
<header class="top">
  <a class="brand" href="{rel}index.html"><span class="logo">▦</span> Cell by Cell <span class="brand-sub">Formül Kütüphanesi</span></a>
  <a class="ig" href="{INSTAGRAM}" rel="noopener" target="_blank">@cellbycell1</a>
</header>
<main>
{body}
</main>
<footer class="foot">
  <p>Her gün bir Excel ve Google E-Tablolar ipucu: <a href="{INSTAGRAM}" rel="noopener" target="_blank">@cellbycell1</a> Instagram'da.</p>
  <p class="small">Excel, Microsoft'un; Google E-Tablolar, Google'ın ticari markasıdır. Bu site ikisiyle de bağlantılı değildir.</p>
</footer>
<script src="{rel}app.js"></script>
</body>
</html>
"""


def copy_block(label, value, primary=False):
    cls = "copy-row primary" if primary else "copy-row"
    return f"""<div class="{cls}">
  <span class="variant">{esc(label)}</span>
  <code class="formula">{esc(value)}</code>
  <button class="copy" type="button" data-copy="{esc(value)}" aria-label="Kopyala: {esc(label)}">Kopyala</button>
</div>"""


def render_item(it):
    parts = []
    if it.get("label"):
        parts.append(f'<h3 class="item-label">{inline(it["label"])}</h3>')
    if it["kind"] == "formula":
        variants = []  # [label, value]; identical values are shown once with the labels joined
        for label, value in (("Excel (Türkçe)", it["tr"]), ("Google E-Tablolar (Türkiye)", it["sheets"]),
                             ("İngilizce Excel / E-Tablolar", it["en"])):
            if not value:
                continue
            same = next((v for v in variants if v[1] == value), None)
            if same:
                same[0] += " · " + label
            else:
                variants.append([label, value])
        if len(variants) == 1 and it["app"] == "both":
            variants[0][0] = "Excel ve E-Tablolar, her dilde aynı"
        rows = [copy_block(label, value, primary=(i == 0)) for i, (label, value) in enumerate(variants)]
        parts.append('<div class="copies">' + "\n".join(rows) + "</div>")
        if it["app"] == "excel":
            parts.append('<p class="app-note">Yalnızca Excel.</p>')
        elif it["app"] == "sheets":
            parts.append('<p class="app-note">Yalnızca Google E-Tablolar.</p>')
    else:
        label = {"shortcut": "Kısayol", "menu": "Menü yolu", "text": "Metin"}[it["kind"]]
        parts.append('<div class="copies">' + copy_block(it.get("variant", label), it["text"], primary=True) + "</div>")
    if it.get("note"):
        parts.append(f'<p class="item-note">{inline(it["note"])}</p>')
    return '<section class="item">' + "\n".join(parts) + "</section>"


def render_example(ex):
    head = "".join(f"<th>{esc(h)}</th>" for h in ex["headers"])
    hl = set(ex.get("highlight_cols", []))
    body = []
    for r in ex["rows"]:
        cells = "".join(f'<td class="{"hl" if j in hl else ""}">{esc(c)}</td>' for j, c in enumerate(r))
        body.append(f"<tr>{cells}</tr>")
    cols = "".join(f"<th>{chr(65 + j)}</th>" for j in range(len(ex["headers"])))
    out = [f"""<div class="sheet-wrap"><table class="sheet">
<thead><tr class="colhdr"><th class="rownum"></th>{cols}</tr>
<tr><th class="rownum">1</th>{head}</tr></thead>
<tbody>{"".join(f'<tr><th class="rownum">{i + 2}</th>{row[4:]}' for i, row in enumerate(body))}</tbody>
</table></div>"""]
    if ex.get("result"):
        out.append(f'<p class="result">Sonuç: {inline(ex["result"])}</p>')
    return "\n".join(out)


def render_entry(e, prev_e, next_e):
    cat, emoji = CATEGORIES[e["category"]]
    funcs = ""
    if e["functions"]:
        funcs = '<p class="funcs">' + " ".join(
            f'<span class="fn"><b>{esc(t)}</b> = {esc(en)}</span>' if t != en else f'<span class="fn"><b>{esc(t)}</b></span>'
            for t, en in e["functions"]) + "</p>"
    items = "\n".join(render_item(it) for it in e["items"])
    steps = ""
    if e.get("steps"):
        steps = "<h2>Nasıl çalışır?</h2><ol class=\"steps\">" + "".join(
            f"<li>{inline(s)}</li>" for s in e["steps"]) + "</ol>"
    example = ""
    if e.get("example"):
        example = "<h2>Örnek</h2>" + render_example(e["example"])
    pitfall = ""
    if e.get("pitfall"):
        pitfall = f'<div class="pitfall"><b>⚠️ Dikkat:</b> {inline(e["pitfall"])}</div>'
    works = f'<p class="works"><b>Nerede çalışır?</b> {inline(e["works_in"])}</p>' if e.get("works_in") else ""
    reel = ""
    if e.get("reel", {}).get("permalink"):
        reel = f"""<a class="reel" href="{esc(e['reel']['permalink'])}" rel="noopener" target="_blank">
  <span class="play">▶</span><span><b>Reel'i izle</b><br><small>Instagram'da {tr_date(e['date'])} tarihli video</small></span></a>"""
    nav = '<nav class="prevnext">'
    nav += f'<a href="{esc(next_e["slug"])}.html">← {esc(next_e["title"])}</a>' if next_e else "<span></span>"
    nav += f'<a href="{esc(prev_e["slug"])}.html">{esc(prev_e["title"])} →</a>' if prev_e else "<span></span>"
    nav += "</nav>"
    body = f"""<article class="entry">
<p class="crumbs"><a href="../index.html">Tüm formüller</a> · <span class="cat">{emoji} {esc(cat)}</span></p>
<h1>{inline(e['title'])}</h1>
<p class="lede">{inline(e['summary'])}</p>
{funcs}
{items}
{steps}
{example}
{pitfall}
{works}
{reel}
</article>
{nav}"""
    desc = re.sub(r"[`*]", "", e["summary"])[:155]
    return page(f"{e['title']} · Cell by Cell", desc, body, "../", f"{BASE_URL}f/{e['slug']}.html")


def search_text(e):
    bits = [e["title"], e["summary"], CATEGORIES[e["category"]][0]]
    for it in e["items"]:
        bits += [it.get("label", ""), it.get("en", ""), it.get("tr") or "", it.get("text", "")]
    for t, en in e["functions"]:
        bits += [t, en]
    bits += e.get("tags", [])
    return " ".join(b for b in bits if b)


def render_index(entries):
    chips = ['<button class="chip on" type="button" data-cat="">Hepsi</button>']
    for key, (label, emoji) in CATEGORIES.items():
        if any(e["category"] == key for e in entries):
            chips.append(f'<button class="chip" type="button" data-cat="{key}">{emoji} {esc(label)}</button>')
    cards = []
    for e in entries:
        cat, emoji = CATEGORIES[e["category"]]
        first = next((it for it in e["items"] if it["kind"] == "formula"), e["items"][0])
        shown = first.get("tr") or first.get("sheets") or first.get("text")
        cards.append(f"""<li class="card" data-cat="{e['category']}" data-q="{esc(search_text(e).lower())}">
  <a href="f/{esc(e['slug'])}.html">
    <span class="cat">{emoji} {esc(cat)}</span>
    <h2>{inline(e['title'])}</h2>
    <code class="formula small">{esc(shown)}</code>
  </a>
  <button class="copy mini" type="button" data-copy="{esc(shown)}" aria-label="Formülü kopyala">Kopyala</button>
</li>""")
    body = f"""<section class="hero">
  <h1>Excel ve Google E-Tablolar formülleri, tek tıkla kopyala</h1>
  <p>Reel'lerde anlattığımız her formül burada: Türkçe Excel'de (<code>;</code> ile), Google E-Tablolar'da ve İngilizce hâliyle.</p>
  <input id="q" type="search" placeholder="Ara: DÜŞEYARA, EĞER, tarih, boşluk…" autocomplete="off" aria-label="Formül ara">
  <div class="chips">{"".join(chips)}</div>
</section>
<p id="count" class="count">{len(entries)} ipucu</p>
<ul class="cards" id="cards">
{chr(10).join(cards)}
</ul>
<p id="empty" class="empty" hidden>Bulunamadı. Başka bir kelime dene ya da Instagram'da bize yaz.</p>"""
    return page("Cell by Cell · Excel ve Google E-Tablolar formül kütüphanesi",
                "Excel ve Google E-Tablolar formülleri Türkçe: tek tıkla kopyala, örnekle öğren, Reel'ini izle.",
                body, "", BASE_URL)


def build():
    entries = load_entries()
    if "--check" in sys.argv:
        print(f"ok: {len(entries)} entries")
        return
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "f").mkdir(parents=True)
    for name in ("style.css", "app.js", "favicon.svg"):
        shutil.copy(SITE / "static" / name, OUT / name)
    (OUT / "index.html").write_text(render_index(entries), encoding="utf-8")
    for i, e in enumerate(entries):
        prev_e = entries[i - 1] if i > 0 else None          # newer
        next_e = entries[i + 1] if i + 1 < len(entries) else None  # older
        (OUT / "f" / f"{e['slug']}.html").write_text(render_entry(e, prev_e, next_e), encoding="utf-8")
    urls = [BASE_URL] + [f"{BASE_URL}f/{e['slug']}.html" for e in entries]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    print(f"built {len(entries)} entries into {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    try:
        build()
    except BuildError as exc:
        sys.exit(f"build_site: {exc}")
