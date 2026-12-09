#!/usr/bin/env python3
"""Render content/<id>/ (article.json + body.html + fragments) into app assets.

Usage: python3 tools/render.py [id ...]     (no ids = every folder in content/)

Authoring DSL used in body.html
  {{r:2,4}}            footnote marker(s)
  {{R}} {{D}} {{S}} {{I}} {{E}} {{F}}   source tags (reported, derived, secondary, inferred, estimated, invented)
  [[id|text]]  [[id#section|text]]   link to another article
  {{figure:fig1}} {{table:t1}}      fragments from content/<id>/figures|tables
  <h2>/<h3> without ids; ids and the contents box are generated

article.json "shortDesc": Wikipedia-style one-liner under the title (<= 60 chars, no full stop).
article.json "coords" {"lat","lon"} and "places" [{"name","lat","lon","section"}]: map pins (Gameplan 2).
  Non-spatial articles (lists, comparisons) set "coords": null and "spatial": false.
article.json "merged_from": ["legacy-id", ...]: legacy pages folded into this article. check.py
  checks their numbers too, and tools/merge.py drops them from catalog.json (their page becomes a redirect).

content/<id>/images.json (optional): internet images from Wikimedia Commons, resolved and licence-checked by
  tools/images/build.py. {{image:key}} places an inline photo figure; {{gallery}} adds a "Gallery" h2 with
  every item that has "gallery": true. Images are loaded at runtime from upload.wikimedia.org (never bundled);
  each figure carries author, licence and a Commons link as its credit.

content/<id>/extra.css (optional): page-specific figure styles from the legacy page, inlined in <head>.

article.json "leadImage": {"file": "lead.svg", "caption": "...", "alt": "..."}
  Required for every converted article (tools/check.py fails without it).
  file is relative to content/<id>/. An .svg is inlined at the top of the infobox
  (so it follows the light/dark CSS variables) and also written standalone to
  assets/lead/<id>.svg; .png/.jpg/.webp files are copied to assets/lead/.
  Feed thumbnails (assets/lead/<id>.png, <id>-dark.png) and Featured-card heroes
  (<id>-hero.jpg, <id>-hero-dark.jpg) come from tools/thumbs.py.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "app/src/main/assets"
TAG = {"R": ("reported", "Reported in the source"), "D": ("derived", "Derived: arithmetic on reported figures"),
       "S": ("sec", "Secondary source"), "I": ("inf", "Inferred: not stated by the source"),
       "E": ("est", "Estimated by a stated method"),
       "F": ("fic", "Invented: part of a fictional scenario, not a real figure")}


def known_ids():
    ids = {p.stem for p in (ASSETS / "articles").glob("*.html")}
    ids |= {p.name for p in CONTENT.iterdir() if p.is_dir()}
    return ids


def slug(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(t)).lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t or "section"


def lead_image(id_, a, d):
    """Return (infobox html, catalog dict) for article.json's leadImage, or ("", None)."""
    li = a.get("leadImage")
    if not li or not li.get("file"):
        return "", None
    src = d / li["file"]
    out_dir = ASSETS / "lead"
    out_dir.mkdir(exist_ok=True)
    alt = html.escape(li.get("alt", ""), quote=True)
    if src.suffix == ".svg":
        svg = src.read_text(encoding="utf-8").strip().replace("__ALT__", alt)
        # standalone copy carries its own palette so it renders outside the article too
        css = (ASSETS / "wiki" / "wiki.css").read_text(encoding="utf-8")
        vars_ = "\n".join(re.findall(r"(:root\{.*?\}|@media \(prefers-color-scheme:dark\)\{:root\{.*?\}\})", css, flags=re.S))
        rules = "\n".join(l for l in css.splitlines() if re.match(r"\s*(\.sm-|\.m-canal|svg text|svg \.)", l))
        standalone = svg.replace(">", ' xmlns="http://www.w3.org/2000/svg">', 1)
        standalone = re.sub(r"(<svg[^>]*>)", r"\1<style>" + vars_ + "\n" + rules + "\nsvg text{font-family:sans-serif}</style>", standalone, count=1)
        (out_dir / f"{id_}.svg").write_text(standalone, encoding="utf-8")
        media = svg
        file = f"lead/{id_}.svg"
    else:
        file = f"lead/{id_}{src.suffix}"
        (out_dir / f"{id_}{src.suffix}").write_bytes(src.read_bytes())
        media = f'<img src="../{file}" alt="{alt}">'
    cap = li.get("caption", "")
    block = f'<div class="ib-img">{media}<div class="ib-cap">{cap}</div></div>'
    entry = {"file": file, "caption": html.unescape(re.sub(r"<[^>]+>", "", cap)), "alt": li.get("alt", "")}
    for k, name in (("thumb", f"{id_}.png"), ("thumbDark", f"{id_}-dark.png"),
                    ("hero", f"{id_}-hero.jpg"), ("heroDark", f"{id_}-hero-dark.jpg")):
        if (out_dir / name).exists():
            entry[k] = f"lead/{name}"
    return block, entry


def render(id_):
    d = CONTENT / id_
    a = json.loads((d / "article.json").read_text(encoding="utf-8"))
    body = (d / "body.html").read_text(encoding="utf-8")
    refs = {r["n"]: r["html"] for r in json.loads((d / "refs.json").read_text(encoding="utf-8"))}
    ids = known_ids()
    warnings = []

    # fragments
    def frag(m):
        kind, name = m.group(1), m.group(2)
        p = d / ("figures" if kind == "figure" else "tables") / f"{name}.html"
        t = p.read_text(encoding="utf-8")
        if kind == "table":
            first_row = re.search(r"<tr.*?</tr>", t, flags=re.S)
            cols = len(re.findall(r"<t[dh]", first_row.group(0))) if first_row else 0
            cells = [re.sub(r"<[^>]+>", "", c) for c in re.findall(r"<td.*?</td>", t, flags=re.S)]
            avg = sum(len(c) for c in cells) / max(1, len(cells))
            cls = "wikitable txt" if (cols <= 3 or (cols <= 4 and avg > 20)) else "wikitable"
            t = re.sub(r"<table(?![^>]*wikitable)([^>]*)>", r'<table class="%s"\1>' % cls, t, count=1)
            t = f'<div class="tbl">{t}</div>'
        return t
    body = re.sub(r"\{\{(figure|table):([\w-]+)\}\}", frag, body)

    # internet images (Wikimedia Commons), resolved by tools/images/build.py; loaded at runtime, never bundled
    imgs = {}
    ip = d / "images.json"
    if ip.exists():
        imgs = {it["key"]: it for it in json.loads(ip.read_text(encoding="utf-8"))["items"]}

    def credit(it):
        au = re.sub(r"(Unknown author)+", "Unknown author", re.sub(r"\s+", " ", html.escape(it["author"][:90])))
        lic = html.escape(it["licence"])
        lic = f'<a href="{it["licence_url"]}">{lic}</a>' if it.get("licence_url") else lic
        return f'{au}. {lic}. <a href="{it["page"]}">Wikimedia Commons</a>'

    def photo(it, tile=False):
        src = it["tile"] if tile else it["thumb"]
        alt = html.escape(it.get("alt") or it["caption"], quote=True)
        dim = f' width="{it["w"]}" height="{it["h"]}"' if False else ""
        return (f'<figure class="photo{" tile" if tile else ""}"><img src="{src}" alt="{alt}" loading="lazy"{dim} '
                f'onerror="this.parentNode.classList.add(\'off\')">'
                f'<div class="off-msg">Image unavailable (needs a connection)</div>'
                f'<figcaption>{it["caption"]}<span class="credit">{credit(it)}</span></figcaption></figure>')

    def image(m):
        it = imgs.get(m.group(1))
        if not it:
            warnings.append(f"image {m.group(1)} not in images.json"); return ""
        return photo(it)
    body = re.sub(r"\{\{image:([\w-]+)\}\}", image, body)

    def gallery(m):
        items = [it for it in imgs.values() if it.get("gallery", True)]
        if not items:
            return ""
        return ('<h2>Gallery</h2><div class="gallery">' + "".join(photo(it, True) for it in items) + "</div>"
                '<p class="gal-note">Images are loaded from Wikimedia Commons when online; credits and licences are under each picture.</p>')
    body = re.sub(r"\{\{gallery\}\}", gallery, body)

    # headings -> ids + toc
    toc, used, h2n, h3n = [], set(), 0, 0

    def head(m):
        nonlocal h2n, h3n
        lvl, inner = m.group(1), m.group(2)
        sid = slug(inner)
        base, k = sid, 2
        while sid in used:
            sid = f"{base}-{k}"; k += 1
        used.add(sid)
        if lvl == "2":
            h2n += 1; h3n = 0
        else:
            h3n += 1
        toc.append((int(lvl), sid, inner))
        return f'<h{lvl} id="{sid}">{inner}</h{lvl}>'
    # split lead (before first h2) from the rest
    first = re.search(r"<h2", body)
    lead, rest = (body[:first.start()], body[first.start():]) if first else (body, "")
    rest = re.sub(r"<h([23])>(.*?)</h\1>", head, rest, flags=re.S)

    # extra standard sections
    extra = ""
    if a.get("see_also"):
        items = "".join(f"<li>[[{s['id']}|{s.get('title') or s['id']}]]{(' — ' + s['note']) if s.get('note') else ''}</li>"
                        for s in a["see_also"])
        sid = "see-also"; toc.append((2, sid, "See also"))
        extra += f'<h2 id="{sid}">See also</h2><ul>{items}</ul>'

    cited = sorted({int(n) for n in re.findall(r"\{\{r:([\d,]+)\}\}", lead + rest + extra) for n in n.split(",")})
    toc.append((2, "references", "References"))
    further = [n for n in sorted(refs) if n not in cited]
    if further:
        toc.append((2, "further-reading", "Further reading"))

    # footnotes
    occ = {}

    def refmark(m):
        out = []
        for n in m.group(1).split(","):
            n = int(n)
            if n not in refs:
                warnings.append(f"ref {n} not in refs.json")
            occ[n] = occ.get(n, 0) + 1
            out.append(f'<a id="r{n}-{occ[n]}" href="#n{n}">[{n}]</a>')
        return '<sup class="ref">' + "".join(out) + "</sup>"
    lead = re.sub(r"\{\{r:([\d,]+)\}\}", refmark, lead)
    rest = re.sub(r"\{\{r:([\d,]+)\}\}", refmark, rest)
    extra = re.sub(r"\{\{r:([\d,]+)\}\}", refmark, extra)

    def lab(i):
        s = ""
        while i > 0:
            i, r = divmod(i - 1, 26); s = chr(97 + r) + s
        return s

    def note(n):
        k = occ.get(n, 0)
        if k == 1:
            back = f'<span class="backrefs"><a href="#r{n}-1" title="Back to text">↑</a></span>'
        else:
            back = '<span class="backrefs">↑ ' + " ".join(
                f'<a href="#r{n}-{i}">{lab(i)}</a>' for i in range(1, k + 1)) + "</span>"
        return f'<li id="n{n}" value="{n}">{refs[n]}{back}</li>'
    notes = '<h2 id="references">References</h2><ol class="notes">' + "".join(note(n) for n in cited if n in refs) + "</ol>"
    if further:
        notes += ('<h2 id="further-reading">Further reading</h2><ul class="notes">' +
                  "".join(f"<li>{refs[n]}</li>" for n in further) + "</ul>")

    full = lead + rest + extra

    # tags
    def tag(m):
        cls, title = TAG[m.group(1)]
        return f'<span class="tag tag-{"reported" if cls=="reported" else cls}" title="{title}">{m.group(1)}</span>'
    full = re.sub(r"\{\{([RDSIEF])\}\}", tag, full)
    lead_html = re.sub(r"\{\{([RDSIEF])\}\}", tag, lead)
    rest_html = full[len(lead):] if False else None  # placeholder (kept simple below)

    # links
    def link(m):
        tid, anchor, text = m.group(1), m.group(2) or "", m.group(3)
        if tid not in ids:
            warnings.append(f"unresolved link [[{tid}]]")
            return text
        return f'<a class="rh" data-id="{tid}" href="{tid}.html{anchor}">{text}</a>'
    link_re = re.compile(r"\[\[([\w-]+)(#[\w-]+)?\|([^\]]+)\]\]")
    full = link_re.sub(link, full)

    # split again after substitutions: lead is everything before the first <h2
    fm = re.search(r"<h2", full)
    lead_html, rest_html = (full[:fm.start()], full[fm.start():]) if fm else (full, "")

    # contents box
    out, depth = [], 0
    n2 = n3 = 0
    items = ""
    for lvl, sid, inner in toc:
        text = re.sub(r"<[^>]+>", "", inner)
        if lvl == 2:
            if depth == 2:
                items += "</ol></li>"; depth = 1
            elif depth == 1:
                items += "</li>"
            items += f'<li><a href="#{sid}">{text}</a>'; depth = 1
        else:
            if depth == 1:
                items += "<ol>"; depth = 2
            else:
                items += "</li>"
            items += f'<li><a href="#{sid}">{text}</a>'
    if depth == 2:
        items += "</li></ol></li>"
    elif depth == 1:
        items += "</li>"
    toc_html = f'<div class="toc"><b>Contents</b><ol>{items}</ol></div>'

    # infobox
    lead_block, lead_entry = lead_image(id_, a, d)
    ib = a.get("infobox")
    ib_html = ""
    if ib:
        rows = ""
        for label, val in ib["rows"]:
            if label == "#":
                rows += f'<tr><td colspan="2" class="ib-h">{val}</td></tr>'
            else:
                rows += f"<tr><th>{label}</th><td>{val}</td></tr>"
        sub = f'<div class="ib-sub">{ib["sub"]}</div>' if ib.get("sub") else ""
        ib_html = f'<div class="infobox"><div class="ib-title">{ib["title"]}</div>{lead_block}{sub}<table>{rows}</table></div>'
        ib_html = re.sub(r"\{\{([RDSIEF])\}\}", tag, ib_html)
        ib_html = link_re.sub(link, ib_html)

    amb = ""
    for b in a.get("ambox", []):
        b_html = link_re.sub(link, re.sub(r"\{\{([RDSIEF])\}\}", tag, b["html"]))
        amb += f'<div class="ambox {b.get("class", "")}"><b>{b["title"]}</b>{b_html}</div>'
    hat = f'<div class="hatnote">{link_re.sub(link, a["hatnote"])}</div>' if a.get("hatnote") else ""

    tagkey = ('<p class="tagkey">Source tags: <span class="tag tag-reported">R</span> reported in the source · '
              '<span class="tag tag-derived">D</span> derived by arithmetic · <span class="tag tag-sec">S</span> secondary source · '
              '<span class="tag tag-inf">I</span> inferred · <span class="tag tag-est">E</span> estimated' +
              (' · <span class="tag tag-fic">F</span> invented (fictional scenario)' if 'tag-fic' in full + ib_html else '') + '.</p>')
    footer = f'<footer>{a.get("footer", "")}</footer>' if a.get("footer") else ""
    kicker = a.get("kicker", "Railway History")
    # page-specific figure styles carried over from the legacy page (company colours, chart marks)
    xp = d / "extra.css"
    extra_css = f"\n<style>{xp.read_text(encoding='utf-8')}</style>" if xp.exists() else ""

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(a['title'])}</title>
<link rel="stylesheet" href="../wiki/wiki.css">{extra_css}
</head><body><div class="wrap">
<div class="kicker">{kicker}</div>
<h1>{a['title']}</h1>
<div class="leadwrap">{hat}{amb}{ib_html}{lead_html}</div>{toc_html}
{rest_html}{notes}{tagkey}{footer}
</div><div id="tip" role="status"></div><script src="../wiki/wiki.js"></script></body></html>
"""
    (ASSETS / "articles" / f"{id_}.html").write_text(page, encoding="utf-8")

    # catalog entry
    cpath = ASSETS / "catalog.json"
    cat = json.loads(cpath.read_text(encoding="utf-8"))
    entry = next((c for c in cat if c["id"] == id_), None)
    if entry is None:
        entry = {"id": id_}; cat.append(entry)
    entry.update({k: a[k] for k in ("title", "shortDesc", "blurb", "region", "era", "kind", "tags", "coords", "places", "related", "categories") if k in a})
    if a.get("coords") is None:
        entry.pop("coords", None)  # non-spatial article: no map pin
    entry["sizeKb"] = len(page.encode()) // 1024
    entry["converted"] = True
    if lead_entry:
        entry["leadImage"] = lead_entry
    else:
        entry.pop("leadImage", None)
    cpath.write_text(json.dumps(cat, indent=1, ensure_ascii=False), encoding="utf-8")
    for w in warnings:
        print(f"  WARN {id_}: {w}")
    print(f"rendered {id_}: {len(page)//1024} KB, {len(cited)} cited refs, {len(toc)} toc entries")


if __name__ == "__main__":
    targets = sys.argv[1:] or sorted(p.name for p in CONTENT.iterdir() if p.is_dir())
    for t in targets:
        render(t)
